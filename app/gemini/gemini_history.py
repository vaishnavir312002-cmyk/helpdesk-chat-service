# backend/chat_service/app/gemini/gemini_history.py

from google.genai.types import Part, Content, UserContent

class ConversationBuilder:

    def build_user(self, text: str):
        """
        Build a valid user message for Gemini.
        UserContent automatically assigns role="user".
        """
        return UserContent(parts=[Part(text=text)])

    def build_model(self, text: str):
        """
        Build a valid model message for Gemini.
        Must manually set role="model".
        """
        return Content(parts=[Part(text=text)], role="model")

    def build_pair(self, user_text: str, model_text: str):
        """
        Build a pair: user → model (assistant)
        """
        return [
            self.build_user(user_text),
            self.build_model(model_text),
        ]

    def get_chat_history(self, history):
        """
        Convert frontend chat history into valid Gemini v1beta format.

        Frontend format expected:
        [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello!"},
            ...
        ]

        Gemini only accepts:
        - "user"
        - "model"
        """

        chat_history = []
        pending_user = None

        for msg in history:
            role = msg.get("role")
            content = msg.get("content")

            if not content:
                continue

            # Handle user messages
            if role == "user":
                pending_user = content

            # Handle assistant messages (convert → model)
            elif role == "assistant":
                if pending_user:
                    # Pair the previous user with this model response
                    chat_history.extend(
                        self.build_pair(pending_user, content)
                    )
                    pending_user = None
                else:
                    # Assistant message without user → treat as model
                    chat_history.append(self.build_model(content))

        # If last turn was only user (no assistant yet)
        if pending_user:
            chat_history.append(self.build_user(pending_user))

        return chat_history
