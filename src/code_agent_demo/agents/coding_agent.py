from langchain.tools import BaseTool
from langchain.agents import create_agent
from code_agent_demo.models import init_chat_model
from code_agent_demo.prompts import apply_prompt_template
from code_agent_demo.tools import (
  bash_tool,
  ls_tool,
  grep_tool,
  tree_tool,
  text_editor_tool,
)


def create_coding_agent(plugin_tools: list[BaseTool] = [], **kwargs):
    """Create a coding agent.

    Args:
        plugin_tools: Additional tools to add to the agent.
        **kwargs: Additional keyword arguments to pass to the agent.

    Returns:
        The coding agent.
    """
    return create_agent(
        model=init_chat_model(),
        tools=[
            bash_tool,
            ls_tool,
            grep_tool,
            tree_tool,
            text_editor_tool,
            *plugin_tools,
        ],
        system_prompt=apply_prompt_template("coding_agent", **kwargs),
        name="coding_agent",
        **kwargs,
    )


coding_agent = create_coding_agent()