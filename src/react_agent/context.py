"""Define the configurable parameters for the agent."""

from typing_extensions import Annotated

import os
from dataclasses import dataclass, field, fields
from typing import Annotated
from dotenv import load_dotenv

from . import prompts

load_dotenv()

@dataclass(kw_only=True)
class Context:
    model: Annotated[str, {"__template_metadata__": {"kind": "llm"}}] = field(
        default=os.environ['MODEL_NAME'],
    )

    base_url: str = field(
        default=os.environ['BASE_URL']
    )

    api_key: str = field(
        default=os.environ['API_KEY']
    )

    max_search_results: int = field(
        default=1,
        metadata={
            "description": "The maximum number of search results to return for each search query."
        },
    )

    max_search_turns: int = field(
        default=3,
    )

    def __post_init__(self) -> None:
        """Fetch env vars for attributes that were not passed as args."""
        for f in fields(self):
            if not f.init:
                continue

            if getattr(self, f.name) == f.default:
                setattr(self, f.name, os.environ.get(f.name.upper(), f.default))
