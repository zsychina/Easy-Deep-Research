"""Utility & helper functions."""

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_core.messages import AnyMessage, AIMessage, HumanMessage

def get_message_contents(messages: list[AnyMessage]):
    if len(messages) == 1:
        return messages[-1].content
    contents = ''
    for message in messages:
        if isinstance(message, AIMessage):
            contents += f'User: {message.content}'
        elif isinstance(message, HumanMessage):
            contents += f'Assistant: {message.content}'
    return contents





def load_chat_model(model_name: str, base_url: str, api_key: str) -> BaseChatModel:
    return init_chat_model(
        model=model_name,
        model_provider='openai',
        temperature=0.0,
        base_url=base_url,
        api_key=api_key
    )
