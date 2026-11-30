"""MIT. Real GraphQL execution and real local MCP; no mocked tool client."""
from __future__ import annotations
import argparse
import asyncio
import importlib.metadata
import json
from pathlib import Path
import socket

SOCKET_ATTEMPTS: list[str] = []


def deny_connect(self, address):
    SOCKET_ATTEMPTS.append(str(address))
    raise AssertionError("This offline test must not connect a Python socket")


socket.socket.connect = deny_connect
socket.socket.connect_ex = deny_connect

from planning_schema import planning_context, schema

SELECTION = "ok tool providerDataRequestSent data"


async def main(args):
    async with planning_context(args.node, args.cli, args.guard) as context:
        async def execute(document, variables=None):
            return await schema.execute(document, variable_values=variables, context_value=context)

        catalog = await execute("{ catalog { " + SELECTION + " } }")
        assert not catalog.errors and catalog.data["catalog"]["ok"]
        assert catalog.data["catalog"]["data"]["total"] == 197
        operation_id = "tiktok_profile"
        operation = await execute("query($id:String!){ operation(operationId:$id){" + SELECTION + "}}", {"id": operation_id})
        assert not operation.errors and operation.data["operation"]["ok"]
        preview = await execute("query($id:String!,$p:JSON!){ preview(operationId:$id,parameters:$p){" + SELECTION + "}}", {"id": operation_id, "p": {"handle": "synthetic_example"}})
        assert not preview.errors and preview.data["preview"]["ok"]
        assert preview.data["preview"]["providerDataRequestSent"] is False
        assert preview.data["preview"]["data"]["request_sent"] is False
        invalid_parameters = await execute("query($id:String!,$p:JSON!){ preview(operationId:$id,parameters:$p){" + SELECTION + "}}", {"id": operation_id, "p": {"unknown_parameter": "synthetic"}})
        assert not invalid_parameters.errors and invalid_parameters.data["preview"]["ok"] is False
        unknown_operation = await execute("{ operation(operationId:\"not_a_real_operation\"){ " + SELECTION + " } }")
        assert not unknown_operation.errors and unknown_operation.data["operation"]["ok"] is False
        before = len(context.calls)
        errors = []
        for document, variables in [
            ("{ executeRequest { ok } }", None),
            ("{ catalog(limit:\"five\") { ok } }", None),
            ("{ catalog(limit:26) { ok } }", None),
            ("query($p:JSON!){preview(operationId:\"tiktok_profile\",parameters:$p){ok}}", {"p": []}),
        ]:
            result = await execute(document, variables)
            assert result.errors
            errors.append([e.message for e in result.errors])
            assert len(context.calls) == before
        sibling = await execute("{ first:catalog(query:\"tiktok\",limit:1){" + SELECTION + "} second:catalog(query:\"youtube\",limit:1){" + SELECTION + "}}")
        assert not sibling.errors
        assert context.max_active_calls == 1 and len(context.calls) == 7
        assert all(not v["providerDataRequestSent"] for v in sibling.data.values())
        output = {
            "strawberryVersion": importlib.metadata.version("strawberry-graphql"),
            "mcpVersion": importlib.metadata.version("mcp"),
            "catalogTotal": 197, "operationId": operation_id,
            "syntheticPreview": preview.data, "nestedInputError": invalid_parameters.data,
            "graphqlErrors": errors, "toolCalls": context.calls,
            "maxConcurrentMcpCalls": context.max_active_calls,
            "pythonSocketAttempts": len(SOCKET_ATTEMPTS),
            "sessionsStarted": 1, "sessionsClosed": 0,
            "httpServerTested": False, "providerCalls": 0, "modelCalls": 0, "paidCalls": 0,
        }
    output["sessionsClosed"] = 1
    assert not SOCKET_ATTEMPTS
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("node", "cli", "guard"):
        parser.add_argument("--" + name, required=True, type=Path)
    asyncio.run(main(parser.parse_args()))
