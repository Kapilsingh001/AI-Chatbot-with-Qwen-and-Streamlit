# app/models/chatbot.py

from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

tokenizer = None
model = None


def load_model():
    global tokenizer, model

    print("Loading tokenizer...")

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        trust_remote_code=True
    )

    print("Loading model...")

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype="auto",
        device_map="auto",
        trust_remote_code=True
    )

    print("Model loaded successfully!")


def generate_reply(user_message: str) -> str:

    if model is None or tokenizer is None:
        raise RuntimeError("Model not loaded. Call load_model() first.")

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful, friendly and concise AI assistant. "
                "Answer clearly and accurately."
            )
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    # Move tensors to the same device as the model
    inputs = {k: v.to(model.device) for k, v in inputs.items()}

    outputs = model.generate(
        **inputs,
        max_new_tokens=150,
        temperature=0.7,
        do_sample=True,
        top_p=0.9,
        repetition_penalty=1.1
    )

    # Remove the prompt and keep only the generated answer
    generated_ids = outputs[:, inputs["input_ids"].shape[-1]:]

    reply = tokenizer.decode(
        generated_ids[0],
        skip_special_tokens=True
    )

    return reply