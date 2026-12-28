from langchain.tools import tool
import pathlib
from schemas import CalculatorInput, TextSearchInput, ReadLocalFileInput, CalculatorOutput, TextSearchOutput, ReadLocalFileOutput


@tool(args_schema=TextSearchInput)
def text_search(keyword: str):
    """Find lines in CloudDesk pricing.txt that contain the given keyword."""

    matches = list()

    with open('knowledge_base/pricing.txt', 'r', encoding='utf-8') as file:
        for line in file.readlines():
            if keyword in line:
                matches.append(line)

        return TextSearchOutput(matches=matches).model_dump()



@tool(args_schema=CalculatorInput)
def calculator(a: float, b: float, operation: str):
    """Performs arithmetic operations on two numbers. Operation input must be one of '+', '-', '*', '/'"""

    if operation == '+':
        return CalculatorOutput(result=a + b).model_dump()
    elif operation == '-':
        return CalculatorOutput(result=a - b).model_dump()
    elif operation == '*':
        return CalculatorOutput(result=a * b).model_dump()
    elif operation == '/' and b != 0:
        return CalculatorOutput(result=a / b).model_dump()
    else:
        return CalculatorOutput(
            result=None,
            error="Invalid operation or division by zero."
            ).model_dump()


@tool(args_schema=ReadLocalFileInput)
def read_local_file(filename: str):
    """Reads a local file and returns its contents."""

    base_dir = pathlib.Path("knowledge_base").resolve()
    path = (base_dir / filename).resolve()

    if not path.is_relative_to(base_dir):
        return ReadLocalFileOutput(
            contents=None,
            error="Invalid file path."
            ).model_dump()
    
    try:
        with open(path, 'r', encoding='utf-8') as file:
            return ReadLocalFileOutput(contents=file.read()).model_dump()

    except FileNotFoundError:
        return ReadLocalFileOutput(
            contents=None,
            error="File not found."
            ).model_dump()
