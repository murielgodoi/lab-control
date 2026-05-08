import os
from importlib import import_module

requests = import_module("requests")
urllib3 = import_module("urllib3")


BASE_URL = "https://laboratorio.ap.utfpr.edu.br"
LOGIN_URL = f"{BASE_URL}/login.php"
PAGINA_AUTENTICADA_URL = os.getenv("LAB_PAGINA_AUTENTICADA_URL", f"{BASE_URL}/")
USUARIO = os.getenv("LAB_USUARIO", "")
SENHA = os.getenv("LAB_SENHA", "")
VERIFICAR_SSL = os.getenv("LAB_VERIFICAR_SSL", "false").lower() in {"1", "true", "yes", "on"}
TIMEOUT = 15


def fazer_login(usuario: str, senha: str, verificar_ssl: bool = True) -> tuple[object, object]:
	if not usuario or not senha:
		raise ValueError("Defina LAB_USUARIO e LAB_SENHA nas variáveis de ambiente.")

	if not verificar_ssl:
		urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

	sessao = requests.Session()
	sessao.headers.update(
		{
			"User-Agent": "Mozilla/5.0",
			"Referer": LOGIN_URL,
		}
	)

	resposta = sessao.post(
		LOGIN_URL,
		data={"username": usuario, "password": senha},
		timeout=TIMEOUT,
		verify=verificar_ssl,
	)
	resposta.raise_for_status()
	html = resposta.text

	if "Usuário:" in html and "Senha:" in html and "Login" in html:
		raise ValueError("Login falhou. Verifique usuário e senha.")

	return sessao, resposta


def acessar_pagina_autenticada(
	sessao: object,
	url: str,
	verificar_ssl: bool = True,
) -> object:
	resposta = sessao.get(url, timeout=TIMEOUT, verify=verificar_ssl)
	resposta.raise_for_status()
	return resposta


def main() -> None:
	try:
		sessao, resposta_login = fazer_login(USUARIO, SENHA, verificar_ssl=VERIFICAR_SSL)
		url_destino = PAGINA_AUTENTICADA_URL or resposta_login.url
		resposta_autenticada = acessar_pagina_autenticada(
			sessao,
			url_destino,
			verificar_ssl=VERIFICAR_SSL,
		)
	except requests.RequestException as erro:
		print(f"Erro de conexão: {erro}")
		return
	except ValueError as erro:
		print(erro)
		return

	print("Login realizado com sucesso.")
	print(f"URL final após login: {resposta_login.url}")
	print(f"Página autenticada acessada: {resposta_autenticada.url}")
	print(f"HTML retornado da página autenticada: {len(resposta_autenticada.text)} caracteres")
	print("\n--- Início da página recebida após o login ---")
	print(resposta_autenticada.text)
	print("--- Fim da página recebida após o login ---")


if __name__ == "__main__":
	main()
