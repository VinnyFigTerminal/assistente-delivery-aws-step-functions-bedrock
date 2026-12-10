"""Ações do fluxo demonstrativo de delivery."""
import json
import os


def lambda_handler(event, context):
    action = event.get("action")
    order = event.get("order") or {}

    if action == "validate":
        items = order.get("items")
        valid = bool(
            isinstance(order.get("id"), str) and order["id"].strip()
            and isinstance(order.get("customer"), str) and order["customer"].strip()
            and isinstance(items, list) and items
            and all(isinstance(item, str) and item.strip() for item in items)
        )
        return {"valid": valid, "order_id": order.get("id")}

    if action == "payment":
        return {
            "approved": order.get("payment_method") == "demo_approved",
            "mode": "demonstration",
        }

    if action == "status":
        return {"order_id": order.get("id"), "status": event.get("status")}

    if action == "message":
        import boto3

        model_id = os.environ["BEDROCK_MODEL_ID"]
        client = boto3.client("bedrock-runtime")
        prompt = (
            "Escreva uma mensagem curta em português ao cliente sobre o pedido. "
            "Use somente os dados fornecidos; não invente prazo, valor ou cobrança. "
            + json.dumps(
                {"cliente": order.get("customer"), "itens": order.get("items"),
                 "status": event.get("status")}, ensure_ascii=False
            )
        )
        response = client.converse(
            modelId=model_id,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": 160, "temperature": 0.3},
        )
        text = " ".join(
            part.get("text", "") for part in response["output"]["message"]["content"]
        ).strip()
        return {"order_id": order.get("id"), "message": text}

    raise ValueError(f"Ação desconhecida: {action}")
