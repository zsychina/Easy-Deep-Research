from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from langgraph.types import Send
from react_agent.context import Context
from react_agent.state import State, InputState, SearchQueryList, Reflection
import react_agent.prompts as prompts
from react_agent.tools import search
from react_agent.utils import load_chat_model, get_message_contents
from langchain_core.messages import AnyMessage, AIMessage, HumanMessage



async def generate_query(state: State, runtime: Runtime[Context]) -> State:
    model = load_chat_model(runtime.context.model,
                            runtime.context.base_url,
                            runtime.context.api_key)
    structured_model = model.with_structured_output(SearchQueryList, stream=False)
    sys = prompts.generate_query_system_prompt
    result: SearchQueryList = await structured_model.ainvoke(
        [{'role': 'system', 'content': sys}, *state.messages]
    )
    return {"search_query": result.query}


def web_search(state: State, runtime: Runtime[Context]) -> State:
    results = []
    for query in state.search_query:
        result = search(query)
        contents = [sr['content'] for sr in result['search_result']]
        results += contents
    return {"web_search_result": results}


async def reflection(state: State, runtime: Runtime[Context]) -> State:
    model = load_chat_model(runtime.context.model,
                            runtime.context.base_url,
                            runtime.context.api_key)
    structured_model = model.with_structured_output(Reflection, stream=False)

    state.research_loop_count += 1
    search_topic = get_message_contents(state.messages)
    sys = prompts.reflection_system_prompt.format(search_topic=search_topic)

    result: Reflection = await structured_model.ainvoke(
        [{'role': 'system', 'content': sys},
         {'role': 'user', 'content': "\n\n---\n\n".join(state.web_search_result)}]
    )

    state.is_sufficient = result.is_sufficient
    state.knowledge_gap = result.knowledge_gap
    state.follow_up_queries = result.follow_up_queries

    state.search_query = result.follow_up_queries

    # state.messages.append({"role": "assistant", "content": f"Knowledge gap: {state.knowledge_gap}"})

    return state


def route_sufficient(state: State, runtime: Runtime[Context]):
    if state.is_sufficient or state.research_loop_count > runtime.context.max_search_turns:
        return Send("finalize_answer", state)
    else:
        return Send("web_search", state)


def finalize_answer(state: State, runtime: Runtime[Context]) -> State:
    model = load_chat_model(runtime.context.model,
                            runtime.context.base_url,
                            runtime.context.api_key)
    
    search_topic = get_message_contents(state.messages)
    sys = prompts.finalize_answer_system_prompt.format(search_topic=search_topic)

    result = model.invoke(
        [{'role': 'system', 'content': sys},
         {'role': 'user', 'content': "\n\n---\n\n".join(state.web_search_result)}]
    )

    return {"messages": [AIMessage(content=result.content)]}


builder = StateGraph(State, input_schema=InputState, context_schema=Context)
builder.add_node(generate_query)
builder.add_node(web_search)
builder.add_node(reflection)
builder.add_node(finalize_answer)

builder.add_edge(START, "generate_query")
builder.add_edge("generate_query", "web_search")
builder.add_edge("web_search", "reflection")
builder.add_conditional_edges(
    'reflection',
    route_sufficient,
    {
        'finalize_answer': 'finalize_answer',
        'web_search': 'web_search',
    }
)
builder.add_edge('finalize_answer', END)

graph = builder.compile()

