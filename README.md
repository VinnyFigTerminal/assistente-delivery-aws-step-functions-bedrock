# Assistente de Delivery com AWS Step Functions e Amazon Bedrock

Protótipo de fluxo de pedidos: validação → autorização demonstrativa → preparo → saída para entrega → entrega demonstrativa → mensagem personalizada. O **AWS Step Functions** coordena as etapas; uma função **AWS Lambda** executa as ações; o **Amazon Bedrock** redige a mensagem final.

## Estrutura

- `template.yaml`: recursos AWS SAM e permissões.
- `statemachine/fluxo.asl.json`: definição do fluxo.
- `src/app.py`: validação, pagamento demonstrativo, status e chamada ao Bedrock.
- `examples/pedido.json`: entrada de exemplo.

## Executar na AWS

Requer conta AWS, [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html), credenciais configuradas e acesso ao modelo Bedrock escolhido na região.

```bash
sam build
sam deploy --guided
```

Use o ARN `DeliveryStateMachineArn` mostrado na saída e inicie uma execução com o conteúdo de `examples/pedido.json` pelo console do Step Functions ou pela CLI:

```bash
aws stepfunctions start-execution --state-machine-arn SEU_ARN --input file://examples/pedido.json
```

Confira as etapas e a mensagem no histórico da execução. O modelo padrão do template é `amazon.nova-lite-v1:0`; ajuste o parâmetro `BedrockModelId` caso sua região use outro modelo compatível com a API Converse.

## Exemplo e limites

A forma de pagamento `demo_approved` aprova o pedido para demonstrar a orquestração. Qualquer outro valor recusa a autorização. **Nenhum pagamento real é processado.** Os status ficam no estado da execução; não há banco de dados nem integração com entregadores. Para produção, conecte um provedor de pagamento, persista os pedidos e atualize a entrega a partir de eventos reais.

O Bedrock recebe apenas nome, itens e status do pedido. A instrução proíbe inventar prazo de entrega ou cobrança. O uso de Lambda, Step Functions e Bedrock pode gerar custos na conta AWS.

## Fluxo

1. Validar identificador, cliente e itens.
2. Autorizar pagamento demonstrativo.
3. Marcar preparo, saída para entrega e conclusão demonstrativa no contexto da execução.
4. Gerar mensagem personalizada pelo Bedrock.
5. Encerrar com sucesso ou falhar com motivo específico.
