from pydantic import BaseModel


class BaseUpdateSchema(BaseModel):
    def patch_dict(self) -> dict:
        return self.model_dump(exclude_unset=True)
