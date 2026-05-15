# READ ME

## How to use
## Setup and Usage

1. **Create the virtual environment:(Install uv)**

   ```bash
   uv venv
   ``` 
2. **Activate the virtual environment:**

   ```bash
   source .venv/bin/activate
   ```

3. **Install packages**

   ```bash
   uv sync
   ```

4. **Prepare the legal documents:**

   - Place all legal documents inside the `legalDocs` folder.
   - Ensure the file names in `legalDocs` exactly match the expected input names used by the script.

5. **Create the `.env` file:**

   In the project root directory, create a `.env` file and add:

   ```env
   GOOGLE_GEMINI_API_KEY=YOUR_KEY
   ```

   Replace `YOUR_KEY` with your actual Google Gemini API key.

6. **Run the script:**

   ```bash
   python draft.py
   ```

## Current Architecture

### Memory

- This AI agent use simple procedural memory.
- After every edit by user, agent compare and summarize the change suggested by user.
- Agent add this summery at the end of the system prompt to be used from next turn.

### Model

- This agent use gemini-2.5-flash, as this one of the free models

### Assumptions

- This agent parse one file at a time.

### Evaluation Mode

- Agent depends on end users edit for evaluation.

## Architecture improvement suggestions

### Memory

- Semantic memory : Keep every document and their final drafts in a vector database. Agent functionality then can be extended to query about documents.

- Episodic memory : Add document noise level detection either deterministically or using LLM. If document exceeds certain threshold, fetch similar  documents and draft from vector db and add as examples(few shot prompting).

- Procedural memory (upgrade) : Instead of edit summery, add specific rule suggested by user as procedural memory. E.g: date format, legal definition, law etc.

- User profile memory : Basic user information to improve user experience

- Organization memory : To keep organization wide rules.

### Model

- Use langchain or similar to abstract specific model.
- Use memory tools to save various memories.
- Add router to route between various models. Use low cost model to determine file noise and route to appropriate higher models.

### Functionality

- Allow multiple similar file parse.
- Check if file already parsed using a traditional database.

### Context management

- When using multiple files: Upload one by one and create shorter document.Extract structured data, discard formatting, preserve substantive content. Combine them to create draft. If documents has natural hierarchy use that.

- When in user edit mode: Use compression method.

### Evaluation

- Add user rating on draft generation based on predefined rubric


## Sample Document Source

- https://www.reddit.com/r/MachineLearning/comments/j5yt90/n_highquality_legal_nlp_dataset/