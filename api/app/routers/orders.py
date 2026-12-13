from fastapi import APIRouter

router = APIRouter(prefix="/orders", tags=["orders"])

# TODO: GET /api/orders (keyset-paginated), POST /api/orders (idempotent on
# client_order_id). State changes go through app.domain.order_state.transition.
