from dataclasses import dataclass, field
from typing import Sequence, List
from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages
from langgraph.managed import IsLastStep
from typing_extensions import Annotated
from pydantic import BaseModel
import operator


class SearchQueryList(BaseModel):
    rationale: str
    query: List[str]


class Reflection(BaseModel):
    is_sufficient: bool
    knowledge_gap: str
    follow_up_queries: list[str]


@dataclass
class InputState:
    messages: Annotated[Sequence[AnyMessage], add_messages] = field(
        default_factory=list
    )


@dataclass
class State(InputState):
    is_last_step: IsLastStep = field(default=False)

    # search_query: Annotated[list[str], operator.add] = field(default_factory=list)
    search_query: list[str] = field(default_factory=list)
    web_search_result: Annotated[list[str], operator.add] = field(default_factory=list)

    is_sufficient: bool | None = None
    knowledge_gap: str | None = None
    follow_up_queries: list[str] = field(default_factory=list)

    research_loop_count: int = field(default=0)


