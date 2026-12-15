from ollama import Client
import database as db
import json

cliente = Client(
    host="http://100.65.145.13:11434"
)

# CONTEXT TYPES
types = ["programação", "estudos", "conversa_atual", "outro"]

# SHORT MEMORY
memory = {
          "user": None,
          "user_date": None,
          "qwen": None,
          "qwen_date": None
          }

# QWEN TOOLS
tools = [
    {
        "type": "function",
        "function": {
            "name": "verify_db",
            "description": """
                Consulta o banco de dados SQLite do agente.
                Utilize quando a pergunta do usuario tem haver com recuperar mensagem, conhecimentos ou informações
                """,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "type": {
                            "type": "string",
                            "enum": types,
                            "description": "tipo da mensagem a pesquisar, um dos tipos do system prompt."
                        },
                        "context": {
                            "type": "string",

                            "description": "UMA palavra-chave curta do assunto pesquisado (ex: python). Não use frases."
                        }
                    },
                    "required": ["type", "context"]

                }
        }
    }
]

# SYSTEM PROMPT
def system_prompt(): 
    return [{
        "role": "system",
        "content": f"""
                    Responda as perguntas de forma curta
                    Classifique o tipo de conversa baseado nestes na variavel types: {types}.
                    Se usar o 'outro', sugira um nome curto para o tipo. Senão, deixe a sugestão vazia.
                    escreva as respostas utilizando JSON estrutrado, conforme este abaixo:

                        "resposta": "{'resposta qwen'}"    
                    
                        "tipo": "{'tipo escolhido'}",

                        "tipo_outro": "{'sugestão escolhida'}"
                        (se o tipo é a opção outro).

                    As mensagens entre você ASSISTENTE e o USUARIO estão salvos na sua memoria de curto prazo: {memory}.
                    A cada nova pergunta do usuário sempre verifica se a {memory} está com conteudo, se tiver, acesse a memoria de curto prazo para entender a pergunta do USER palavras do genêro 'dela', 'isso' e 'aquilo'.
                    caso o USUARIO falar algo que NÃO aparece na memoria de curto prazo (ex.: 'aquela vez que...', 'semana passada'), utilize a ferramenta 'verify_db' buscar na memoria antes de responder.

                    REGRAS PARA UTILIZAR UMA TOOL:
                    1. Antes de responder, analise se precisa utilizar alguma ferramenta.
                    2. Se precisar de informações armazenadas no banco de dados, utilize o verify_db.
                    3. Não invente informações que podem ser recuperadas através das ferramentas, se não souber mesmo utilizando as ferramentas apenas fale: eu não sei.
                    4. Após receber um resultado de uma ferramenta, analise as informações e formula sua resposta e analise-a 3 vezes para ver se as informações está corretas.
                    5. Não diga que executou uma ferramenta se ela não foi executada.

                    """
    }
]

while True:
    user_question = input("user:/ ")

    if user_question == "sair":
        break
    if user_question == "finalizado":
        memory["user"] = "none"
        memory["user_date"] = "none"
        memory["qwen"] = "none"
        memory["qwen_date"] = "none"
        break
        
        

    mensagens = system_prompt() + [
        {
            "role": "user",
            "content": user_question
        }
    ]


    resposta = cliente.chat(
        model="qwen4",
        messages=mensagens,
        tools=tools
    )
    conteudo = resposta.message.content

    # ACESSO A MEMORIA DE CURTO PRAZO
    if conteudo:
        memory["user"] = user_question

        dados = json.loads(conteudo)
        qwen_aswer = dados.pop("resposta", None)

        memory["qwen"] = qwen_aswer

        print(f"memoria: {memory}")


    if resposta.message.tool_calls:
        mensagens.append(resposta.message)

        for chamada in resposta.message.tool_calls:
            nome = chamada.function.name
            argumentos = chamada.function.arguments

            print("ferramenta solicitada:", nome)
            print("argumentos:", argumentos)

            if nome == "verify_db":
                resultado = db.verify_db(**argumentos)

                mensagens.append({
                    "role": "tool",
                    "tool_name": nome,
                    "content": json.dumps(resultado, ensure_ascii=False)
                })


        resposta = cliente.chat(
            model="qwen4",
            messages=mensagens,
            format="json"
        )

    conteudo = resposta.message.content

    try:
        dados = json.loads(conteudo)
    except json.JSONDecodeError:
        mensagens.append({"role": "assistant", "content": conteudo})
        mensagens.append({"role": "user", "content": "Reescreva sua resposta anterior no formato JSON pedido."})
        resposta = cliente.chat(model="qwen4", messages=mensagens, format="json")
        conteudo = resposta.message.content
        dados = json.loads(conteudo)

    tipo = dados.get("tipo")
    resposta_qwen = dados.get("resposta")
    tipo_outro = dados.get("tipo_outro")

    if tipo_outro:
        db.Informations(user_question, "assistant", resposta_qwen, tipo_outro)
    else:
        db.Informations(user_question, "assistant", resposta_qwen, tipo)
    print("Qwen:/", conteudo)
