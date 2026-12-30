"""Entradas y salidas del clustering."""
from pydantic import BaseModel, Field, model_validator

Porcentaje = Field(ge=0, le=100, allow_inf_nan=False)


class PerfilNuevo(BaseModel):
    gpc_kg_hab_dia: float = Field(ge=0, le=10, allow_inf_nan=False)
    comp_food_organic_waste_pct: float = Porcentaje
    comp_paper_cardboard_pct: float = Porcentaje
    comp_plastic_pct: float = Porcentaje
    comp_glass_pct: float = Porcentaje
    comp_metal_pct: float = Porcentaje
    comp_other_pct: float = Porcentaje

    @model_validator(mode="after")
    def composicion_posible(self):
        suma = sum(v for k, v in self.model_dump().items() if k.startswith("comp_"))
        if suma > 100.5:
            raise ValueError(f"La composición suma {suma:.1f} %: no puede pasar de 100 %.")
        return self


class Vecino(BaseModel):
    pais: str
    iso3c: str
    cluster: int
    income_id: str | None
    region_id: str | None
    distancia: float


class Perfil(BaseModel):
    cluster: int
    valores: dict[str, float]
    vecinos: list[Vecino]
    distancias: dict[int, float] | None
    en_frontera: bool
