from pydantic import BaseModel


class AgentState(BaseModel):
    goal: str
    messages: list[str] = []
    current_step: int = 0
    max_steps: int = 5
    final_answer: str | None = None
    tool_calls: list[dict] = []
    observations: list[dict] = []
    plan: list[str] = []
    is_finished: bool = False
    tool_results: list[dict] = []
    notes: list[str] = []
    done_criteria: list[str] = []
    stop_reason: str | None = None
    no_progress_count: int = 0
    max_no_progress: int = 2


class PlanOutput(BaseModel):
    plan: list[str]
    done_criteria: list[str]

class ObservationOutput(BaseModel):
    is_finished: bool = False
    notes: list[str] = []


class CalculatorInput(BaseModel):
    a: float
    b: float
    operation: str


class TextSearchInput(BaseModel):
    keyword: str


class ReadLocalFileInput(BaseModel):
    filename: str


class CalculatorOutput(BaseModel):
    result: float | None
    error: str | None = None


class TextSearchOutput(BaseModel):
    matches: list[str] | None
    error: str | None = None


class ReadLocalFileOutput(BaseModel):
    contents: str | None
    error: str | None = None


class IntentOutput(BaseModel):
    should_exit: bool = False