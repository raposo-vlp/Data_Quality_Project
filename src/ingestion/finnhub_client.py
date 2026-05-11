# %% =========================

# Imports e configuração

import os
import requests
from dotenv import load_dotenv
from typing import Dict, Any, Optional

# Carrega variáveis do .env
load_dotenv()

API_KEY = os.getenv("FINNHUB_API_KEY")
BASE_URL = "https://finnhub.io/api/v1"

if not API_KEY:
    raise ValueError("API key não encontrada. Verifique o arquivo .env")

# %% =========================

# Classe principal

class FinnhubClient:
    def __init__(self, api_key: str = API_KEY):
        self.api_key = api_key

    def _make_request(self, endpoint: str, params: Dict[str, Any]) -> Optional[Dict]:
        """
        Método interno para realizar requisições HTTP com tratamento de erro.
        """
        url = f"{BASE_URL}/{endpoint}"
        params["token"] = self.api_key

        try:
            response = requests.get(url, params=params, timeout=10)

            # Status HTTP
            if response.status_code == 200:
                data = response.json()

                # Caso a API retorne erro dentro do JSON
                if isinstance(data, dict) and data.get("error"):
                    print(f"[API ERROR] {data['error']}")
                    return None

                return data

            elif response.status_code == 429:
                print("[ERROR] Rate limit atingido (429).")
                return None

            else:
                print(f"[ERROR] Status inesperado: {response.status_code}")
                print(response.text)
                return None

        except requests.exceptions.Timeout:
            print("[ERROR] Timeout na requisição.")
            return None

        except requests.exceptions.ConnectionError:
            print("[ERROR] Falha de conexão com a API.")
            return None

        except Exception as e:
            print(f"[ERROR] Erro inesperado: {e}")
            return None

# Métodos públicos
# =========================

    def get_quote(self, symbol: str) -> Optional[Dict]:
        """
        Retorna o preço atual da ação.
        Endpoint: /quote
        """
        return self._make_request("quote", {"symbol": symbol})


    def get_profile(self, symbol: str) -> Optional[Dict]:
        """
        Retorna informações da empresa.
        Endpoint: /stock/profile2
        """
        return self._make_request("stock/profile2", {"symbol": symbol})
    
    def get_company_news(
        self,
        symbol: str,
        _from: str,
        to: str
    )       -> Optional[Dict]:
        """
        Retorna notícias relacionadas à empresa.
        Endpoint: /company-news

        Parâmetros:
        symbol: ticker (ex: AAPL, PETR4.SA)
        _from: data inicial (YYYY-MM-DD)
        to: data final (YYYY-MM-DD)
        """
        return self._make_request(
            "company-news",
            {
                "symbol": symbol,
                "from": _from,
                "to": to
            }
        )
    

if __name__ == "__main__":
    import time

    client = FinnhubClient()

    # Teste quote
    print("\n=== QUOTE ===")
    quote = client.get_quote("AAPL")
    print(quote)