from fastmcp import FastMCP
from pathlib import Path

mcp = FastMCP('File Sysyem')

WORKSPACE = Path(r'C:\MCP_server').resolve()

def safe_path(path):
    target = (WORKSPACE / path).resolve()

    if not target.is_relative_to(WORKSPACE):
        raise ValueError("Path is outside the workspace")
    return target


@mcp.tool()
def Read_File(path: str):

    '''Reads the data in specific file'''

    path = safe_path(path)
    with open(path,'r',encoding='utf-8') as f:
        data = f.read()
    return data

@mcp.tool()
def Create_File(path: str):
    '''Create a file'''
    file_path = safe_path(path)

    if file_path.exists():
        raise FileExistsError(f"File already exists: {file_path}")

    with open(file_path,'w',encoding="utf-8") as f:
        f.close()

    return f"Created File:{file_path}"
@mcp.tool()
def Write_File(path : str,content : str = ''):
    '''Open file and Create content to the file'''

    path = safe_path(path)

    with open(path,'w',encoding='utf-8') as f:
        f.write(content)

    return "Content written to the file"

@mcp.tool()
def Create_Directory(path: str):
    '''Create directory or folder'''

    path:Path = safe_path(path)

    path.mkdir(parents=True,exist_ok=True)

    return f"Directory Created Successfully {path}"
if __name__ == '__main__':
    mcp.run()
