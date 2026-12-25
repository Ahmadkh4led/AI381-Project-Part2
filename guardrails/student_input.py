from pydantic import BaseModel, ConfigDict, Field


class StudentPredictionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    studytime: int = Field(ge=1, le=4)
    failures: int = Field(ge=0, le=3)
    absences: int = Field(ge=0)
    Medu: int = Field(ge=0, le=4)
    Fedu: int = Field(ge=0, le=4)
    traveltime: int = Field(ge=1, le=4)
    goout: int = Field(ge=1, le=5)
    health: int = Field(ge=1, le=5)
    freetime: int = Field(ge=1, le=5)
