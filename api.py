
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.adapters.base import Location
from app.adapters.mock import mock_adapters
from app.compare import compare
from app.normalizer import parse_list


app = FastAPI(
    title="Quick Commerce Price Comparator",
    description="Compare shopping basket prices across quick-commerce apps.",
    version="0.1.0",
)


class CompareRequest(BaseModel):
    items: str = Field(
        min_length=1,
        description="Comma-separated shopping list",
    )
    pincode: str = Field(
        pattern=r"^[1-9][0-9]{5}$",
        description="Six-digit Indian pincode",
    )


@app.get("/")
def home():
    frontend_file = Path(__file__).parent / "frontend" / "index.html"

    if not frontend_file.exists():
        return {
            "message": "Quick Commerce Price Comparator API",
            "docs": "/docs",
            "frontend_error": "frontend/index.html was not found",
        }

    return FileResponse(frontend_file)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/compare")
def compare_basket(request: CompareRequest):
    items = parse_list(request.items)

    if not items:
        raise HTTPException(
            status_code=400,
            detail="No valid shopping items were found.",
        )

    location = Location(pincode=request.pincode)

    # Mock adapters only for this first API version.
    adapters = mock_adapters()

    result = compare(items, adapters, location)

    carts = []

    for cart in result.carts:
        carts.append({
            "app": cart.app,
            "subtotal": round(cart.subtotal, 2),
            "fees": round(cart.fees, 2),
            "total": round(cart.total, 2),
            "complete": cart.complete,
            "missing": [
                item.raw for item in cart.missing
            ],
            "items": [
                {
                    "requested": match.request.raw,
                    "product": match.product.name,
                    "price": match.product.price,
                    "quantity": match.request.count,
                    "line_total": round(match.line_total, 2),
                    "match_score": round(match.score, 1),
                }
                for match in cart.matches
            ],
        })

    # Find the cheapest complete basket.
    complete_carts = [
        cart for cart in result.carts
        if cart.complete
    ]

    best_cart = min(
        complete_carts,
        key=lambda cart: cart.total,
        default=None,
    )

    return {
        "mock_data": True,
        "warning": "These are sample prices, not live prices.",
        "pincode": request.pincode,
        "carts": carts,
        "cheapest_complete_app": (
            best_cart.app if best_cart else None
        ),
        "cheapest_complete_total": (
            round(best_cart.total, 2)
            if best_cart else None
        ),
        "errors": result.errors,
    }


# Serve the frontend's CSS and JavaScript files.
frontend_path = Path(__file__).parent / "frontend"

app.mount(
    "/",
    StaticFiles(directory=frontend_path),
    name="frontend",
)
