import asyncio
import os

import agntid


async def main() -> None:
    mcp_url = os.environ["AGNTID_MCP_URL"]
    agent_id = "quick-start-agent"
    user_id = "quick-start-user"
    prompt = "Add 11 and 22"

    async with agntid.AgntidMCPClient(
        mcp_url,
        access_token=os.getenv("AGNTID_ACCESS_TOKEN") or None,
    ) as client:
        tools = await agntid.get_tools_list(client)
        tool_names = {tool.name for tool in tools}
        if "demo_add_numbers" not in tool_names:
            raise RuntimeError(
                "demo_add_numbers is not available. Review the runtime profile."
            )

        task_id = agntid.create_task(agent_id, user_id, prompt)
        wrapped = agntid.wrap_client(client, task_id)

        async with agntid.task_context(client, task_id):
            ok, message = await agntid.send_task_open_checked(
                client, task_id, agent_id, user_id, prompt
            )
            if not ok:
                raise RuntimeError(f"Task was not accepted: {message}")

            result = await wrapped.call_tool_async(
                "demo_add_numbers",
                {"first_number": 11, "second_number": 22},
            )

            if getattr(result, "denied", False):
                print(result)
                raise SystemExit(1)

            payload = (
                result.get("structuredContent", result)
                if isinstance(result, dict) else result
            )
            if (
                result is None
                or (isinstance(result, dict) and result.get("isError") is True)
                or (isinstance(payload, dict) and "error" in payload)
            ):
                print(result)
                raise SystemExit(1)

            print("Protected result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())
  
