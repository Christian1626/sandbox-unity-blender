"""Run with mcp-for-blender's Python. Keep the interactive Blender file open."""
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main(stage):
    if stage not in ("rig", "blocking", "curves", "secondary", "final"):
        raise ValueError(f"Unknown stage: {stage}")
    folder = Path(__file__).resolve().parents[1]
    # The MCP host uses its own Blender binary, but never loads our file into the user's session.
    code = f"""
import bpy, subprocess, tempfile, shutil
from pathlib import Path
folder = Path({str(folder)!r})
print("Live scene retained:", bpy.context.scene.name, "dirty:", bpy.data.is_dirty)
with tempfile.TemporaryDirectory(dir=folder) as temp:
    copy = Path(temp) / "Astra.blend"
    shutil.copyfile(folder.parent / 'orc_blademaster_astra' / 'Maitre_des_Lames.blend', copy)
    result = subprocess.run([bpy.app.binary_path, '--background', '--factory-startup',
        '--disable-autoexec', str(copy), '--python-exit-code', '1',
        '--python', str(folder / 'scripts' / 'build.py'), '--', {stage!r}],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(result.stdout[-2800:])
    print("BUILD_EXIT", result.returncode)
"""
    server = StdioServerParameters(command=str(Path.home()/".local/bin/mcp-for-blender"),
                                   env={"DISABLE_TELEMETRY":"true","DO_NOT_TRACK":"1"})
    async with stdio_client(server) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            result = await session.call_tool("execute_blender_code", {"code":code})
            text = result.content[0].text
            print(text)
            if result.isError or "BUILD_EXIT 0" not in text:
                raise RuntimeError("Blender MCP build failed")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
