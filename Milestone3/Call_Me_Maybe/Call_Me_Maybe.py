import sys, argparse
from pathlib import Path
from typing import Any
# import json, numpy, pydantic


# RUN COMMAND:
# uv run python -m src [--functions_definition <function_definition_file>]
#                      [--input <input_file>] [-- output <output_file>]

# 1. Prompt: Your natural language question
#       Example: "What is the sum of 2 and 3?"
# 2. Tokenization: The text is broken into subword units (tokens).
#       Unlike simple word splitting, tokenizers often include leading spaces,
#       handle punctuation, and split words into smaller components using
#       algorithms such as BPE or SentencePiece.
#       Example (realistic): ["What", "˙Gis", "˙Gthe", "˙Gsum", "˙Gof", "˙G2",
#       "˙Gand", "˙G3", "?"]
#       The symbol "˙G", indicates a preceding space; real tokenizers preserve
#       such details to reconstruct text accurately.
# 3. Input IDs: Tokens are converted to numerical IDs the model understands.
#       Example (illustrative): [892, 318, 262, 4771, 286, 16, 290, 17, 30]
# 4. LLM Processing: The model processes these numbers through its neural
#       network.
# 5. Logits: The model outputs probability scores for each possible next token.
#       Example: token_5: 0.001, token_42: 0.85, token_100: 0.02, ...
# 6. Token Selection: The next token is chosen based on these probabilities,
#       usually the one with the highest score. At this stage, techniques like
#       constrained decoding can be applied to restrict the token choices and
#       ensure outputs follow a specific structure, such as generating 100%
#       valid JSON.

# Prompt -> Tokenization -> Input IDs -> LLM -> Logits -> Next Token Selection
def parser() -> argparse.Namespace:
    # Si crea un dizionario con gia' i valori di default, in caso manchino
    # delle flag
    new_dict: dict[str: str] = {
        "functions_definition": "data/input/functions_definition.json",
        "input": "data/input/function_calling_tests.json",
        "output": "data/output/function_calls.json"
    }
    parserino = argparse.ArgumentParser()
    parserino.add_argument(
        "--functions_definition",
        default=new_dict["--functions_definition"],
        help="Path of functions_definition.json"
    )
    parserino.add_argument(
        "--input",
        default=new_dict["--input"],
        help="Path of input_file.json"
    )
    parserino.add_argument(
        "--output",
        default=new_dict["--output"],
        help="Path of output_file.json"
    )
    return parserino.parse_args()


def main() -> None:
    try:
        parserone = parser(sys.argv)
        print(parserone)
    except Exception as e:
        print(f"Got Exception: {e}")


if __name__ == "__main__":
    main()
