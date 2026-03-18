How to run
1. Install dependencies

pip install -r requirements.txt

2. Set up your API key — copy .env.example to .env and fill in:
GEMINI_API_KEY=AIza...
or
ANTHROPIC_API_KEY=sk-ant-...
Get one at console.anthropic.com. (Or paste it into the UI field at runtime.)

3. Start the server

python main.py

Then open http://127.0.0.1:8000

4. Use it

Drop in one or more conversations.json files
Click Generate — real-time progress streams to the page
Click Download to get profile_documents.zip with all 8 .md files
