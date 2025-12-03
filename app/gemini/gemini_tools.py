# backend/chat_service/app/gemini/gemini_tools.py

from google.genai import types
from backend.chat_service.app.gemini.gemini_llm import GeminiLLM
from backend.chat_service.app.gemini.system_prompt import system_prompt
from backend.chat_service.app.apis.apis_clients import Api
from backend.chat_service.app.gemini.gemini_history import ConversationBuilder

# Shared objects
geminillm = GeminiLLM()
apis_knowledge_base = Api()
conversationbuilder = ConversationBuilder()


# ------------------------------------------------------------
# Convert history to Gemini-compatible role format
# ------------------------------------------------------------
def convert_history_to_parts(history_list):
    """
    Converts Streamlit chat messages into Gemini types.Content.
    Converts assistant → model (required for new GenAI API).
    """

    converted = []

    for h in history_list:

        # Streamlit dictionary format
        if isinstance(h, dict):
            role = h.get("role", "user")
            txt = h.get("content", "")

        else:
            # ChatMessage format
            role = getattr(h, "role", "user")
            txt = ""
            if hasattr(h, "parts") and h.parts:
                txt = h.parts[0].text

        # 🔥 important fix — convert assistant → model
        if role == "assistant":
            role = "model"

        converted.append(
            types.Content(
                role=role,
                parts=[types.Part(text=txt)]
            )
        )

    return converted


class GeminiTools:
    def __init__(self, geminillm: GeminiLLM = geminillm, result=None):
        self.geminillm = geminillm
        self.result = result

        # -----------------------------
        # TOOL: register complaint
        # -----------------------------
        self.api_register_complaint = {
            "name": "api_register_complaints",
            "description": (
                "Register an IT Helpdesk complaint with name, mobile number and issue details."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "mobile_number": {
                        "type": "string",
                        "minLength": 10,
                        "maxLength": 10,
                        "pattern": "^[0-9]{10}$",
                    },
                    "complaints": {
                        "type": "object",
                        "properties": {
                            "complaint_details": {"type": "string"}
                        },
                        "required": ["complaint_details"]
                    },
                },
                "required": ["name", "mobile_number", "complaints"],
            },
        }

        # -----------------------------
        # TOOL: check complaint status
        # -----------------------------
        self.api_complaint_status = {
            "name": "api_complaint_status",
            "description": (
                "Check status of existing complaint using mobile number and complaint_id."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "mobile_number": {
                        "type": "string",
                        "minLength": 10,
                        "maxLength": 10,
                        "pattern": "^[0-9]{10}$",
                    },
                    "complaint_id": {"type": "string"},
                },
                "required": ["mobile_number", "complaint_id"],
            },
        }

        # Put tools into tool config
        self.tools = types.Tool(
            function_declarations=[
                self.api_register_complaint,
                self.api_complaint_status,
            ]
        )

        self.config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[self.tools],
        )

    # -------------------------------------------------------
    # DIRECT TOOL PICK (non-streaming)
    # -------------------------------------------------------
    def pick_the_tool(self, prompt_text: str):

        contents = [
            types.Content(
                role="user",
                parts=[types.Part(text=prompt_text)]
            )
        ]

        response = self.geminillm.client.models.generate_content(
            model=self.geminillm.model_id,
            config=self.config,
            contents=contents,
        )

        self.result = response
        return response

    # -------------------------------------------------------
    # STREAMING CHATBOT (frontend uses this)
    # -------------------------------------------------------
    def pick_right_tool(self, prompt: str, history: list):

        # Convert Streamlit history
        converted_history = convert_history_to_parts(history)

        # Start chat session
        chat = self.geminillm.client.chats.create(
            model=self.geminillm.model_id,
            config=self.config,
            history=converted_history,
        )

        if not chat:
            return "⚠️ Unable to initialize chat session."

        # Start streaming reply
        response_stream = chat.send_message_stream(prompt)
        final_response_text = ""

        for chunk in response_stream:

            # ------------------------------------------------------
            # CASE 1: Normal text generated by model
            # ------------------------------------------------------
            if chunk.text:
                final_response_text += chunk.text
                continue

            # ------------------------------------------------------
            # CASE 2: Tool call detected
            # ------------------------------------------------------
            if not chunk.candidates:
                continue

            part = chunk.candidates[0].content.parts[0]

            if not hasattr(part, "function_call"):
                continue

            fc = part.function_call

            tool_name = fc.name
            tool_args = fc.args

            # --------------------------
            # Execute backend API tool
            # --------------------------
            if tool_name == "api_register_complaints":
                api_response = apis_knowledge_base.register_complaints(tool_args)

            elif tool_name == "api_complaint_status":
                api_response = apis_knowledge_base.check_status(tool_args)

            else:
                api_response = {"error": "Unknown tool invoked"}

            # ----------------------------------------
            # Rewrite API response using Gemini itself
            # ----------------------------------------
            final_response_text = self.geminillm.generate_response(
                "Rewrite clearly:\n" + str(api_response)
            )

        return final_response_text
