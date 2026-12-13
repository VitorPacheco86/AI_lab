from ollama import Client
import database as db
import json

cliente = Client(
    host="http://100.65.145.13:11434"
)

# CONTEXT TYPES
types = ["programação", "estudos", "conversa_atual", "outro"]
type_chosed = []

model_message = [
    {
        "role": "system",
        "content": f"""
                    Responda as perguntas de uma maneira curta.
                    Classifique o tipo de conversa baseado nestes na variavel types: {types}.
                    Se usar o 'outro', sugira um nome curto para o tipo. Senão, deixe a sugestão vazia.
                    Responda as classificações utilizando JSON estrutrado, conforme este abaixo:

                        "tipo": "{'tipo escolhido'}",
                        (se o tipo escolhido for "outro")

                        "tipo_outro": "{'sugestão escolhida'}"

                    """
    }
]

while True:
    user_question = input("user:/ ")

    if user_question == "sair":
        break

    resposta = cliente.chat(
        model="qwen4",
        messages=model_message + [
            {
                "role": "user",
                "content": user_question
            }
        ],
        format="json"
    )
    # transforma resposta do qwem em json
    conteudo = resposta.message.content

    dados = json.loads(conteudo)

    tipo = dados["tipo"]
    tipo_outro = dados["tipo_outro"]

    if tipo == "outro":
        print("tipo escolhido:", tipo_outro)
    # db.Informations(user_question, "assistant", resposta.message.content)
    print("Qwen:/", resposta.message.content)