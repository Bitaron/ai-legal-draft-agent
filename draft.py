from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
from pathlib import Path
import mimetypes

MODEL_NAME = "gemini-2.5-flash"
SYSTEM_PROMPT = "./prompts/systemPrompt.md"
SYSTEM_PROMPT_V2 = "./prompts/systemPromptV2.md"
LLM_NAME = "Me > \n"
INPUT_FILE_PATH = "./legalDocs/"
OUTPUT_FILE_PATH = "./legalDocs/"

load_dotenv()


def main():
    llm_loop()


def llm_loop():
    print("Welcome. I am and expert legal. Use Following commands:")
    print(get_commands())
    api_key = os.getenv("GOOGLE_GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    history = []
    # encoding = tiktoken.encoding_for_model(MODEL_NAME)
    isInDraftEditMode = False
    history = []
    draft_version = 1
    promptVersion = 1
    while 1 == 1:
        userCommand = input("You > \n")
        if "#n" in userCommand:
            draft_version = 1
            promptVersion = int(userCommand[-1])
            print('Using Version: ' + str(promptVersion))
            if len(history) > 2:
                add_memory(client, history, promptVersion)
            isInDraftEditMode = False
            history.clear()
            fileName = input("File name > \n")
            new_file_context = (
                "Here is a new document. Create draft according to your system prompt"
            )

            fileFullPath = INPUT_FILE_PATH + fileName
            response = call_llm_with_file(
                client, new_file_context, fileFullPath, promptVersion
            )
            draft_file_name = get_draft_file_name(draft_version, promptVersion, fileName)
            with open(OUTPUT_FILE_PATH + draft_file_name, "w", encoding="utf-8") as f:
                f.write(response.text)
            print(LLM_NAME + "Draft saved in: " + draft_file_name)
            userCommand = input("You > \n")
            isInDraftEditMode = True
            history.append("{role= user, content=" + new_file_context + "}")
            history.append("{role= assistant, content=" + response.text + "}")

        if isInDraftEditMode:
            draft_version += 1
            history.append("{role= user, content=" + userCommand + "}")
            context = "\n".join(history)
            response = call_llm(client, context, promptVersion)
            draft_file_name = get_draft_file_name(draft_version, promptVersion, fileName)
            with open(OUTPUT_FILE_PATH + draft_file_name, "w", encoding="utf-8") as f:
                f.write(response.text)
            print(LLM_NAME + "Draft saved in: " + draft_file_name)
            history.append("{role= assistant, content=" + response.text + "}")
            userCommand = input("You > \n")

        else:
            print(get_commands())

def get_draft_file_name(draft_version, promptVersion, fileName):
    draft_file_name = (
                fileName
                + "s"
                + str(promptVersion)
                + "version_"
                + str(draft_version)
                + ".txt"
            )
    
    return draft_file_name


def add_memory(client, history, promptVersion):
    context = "###Input\n".join(history)
    context += (
        "###Description"
        "Input is chat history between you and user. It contains users edits and suggestions on your draft generation."
        "###Input format"
        "Every line represent chat history in json format."
        "###Output"
        "Analyze the the chat history and create for yourself structured rules. It will be added to your system prompt."
        "So that you can remember"
    )
    response = call_llm(client, context, promptVersion)
    if promptVersion == 1:
        file_path = Path(SYSTEM_PROMPT)
    else:
        file_path = Path(SYSTEM_PROMPT_V2)
    with file_path.open("w") as file:
        file.write(response)


def call_llm(client, context, promptVersion):
    response = client.models.generate_content(
        model=MODEL_NAME, contents={"text": context}, config=get_llm_config(promptVersion)
    )
    return response


def call_llm_with_file(client, context, file, promptVersion):
    file_path = Path(file)
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = "application/octet-stream"
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(data=file_path.read_bytes(), mime_type=mime_type),
            context,
        ],
        config=get_llm_config(promptVersion),
    )
    return response


def get_llm_config(promptVersion):
    return {
        "temperature": 0.5,
        "top_p": 0.95,
        "top_k": 20,
        "system_instruction": get_system_instruction(promptVersion),
    }


def get_system_instruction(version):
    if version == 1:
        content = Path(SYSTEM_PROMPT).read_text()
    else:
        content = Path(SYSTEM_PROMPT_V2).read_text()
    return content


def get_commands():
    commands = (
        "1. Type <#n><version> to start a new document draft session. Version is 1 or 2 \n"
        "2. Type <#exit> to shut me down"
    )
    return commands


if __name__ == "__main__":
    main()
