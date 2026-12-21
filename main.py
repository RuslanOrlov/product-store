# Ctrl + Shift + X  - открыть панель расширений с нужным ИИ помощником и
#                     полностью отключить/включить (Disable / Enable)
#                     (если не видно нужное расширение, в строке поиска
#                     написать GitHub Copilot Chat)

# Ctrl + Shift + P  - открыть палитру команд и набрать GitHub Copilot: Disable/Enable
#                     (или имя другого помощника), чтобы найти нужную команду
#                     и нажать Enter, чтобы отключить/включить ИИ помощника

# Закомментировать несколько строк  - Ctrl + K, затем Ctrl + C
# Раскомментировать несколько строк - Ctrl + K, затем Ctrl + U

from fastapi import FastAPI

from app.api.v1.api_category import router as category_router
from app.api.v1.api_product import router as product_router
from app.database import Base, engine

app = FastAPI()

app.include_router(category_router, prefix="/api/v1/categories", tags=["Categories"])
app.include_router(product_router, prefix="/api/v1/products", tags=["Products"])


@app.get("/health")
def check_health():
    return {"Status": "200"}


Base.metadata.create_all(bind=engine)
