"""Le e grava os arquivos trancados do painel (evento.cripto.json e historico.cripto.json).

AES-GCM com a chave SHA-256("painel|" + CHAVE_CODIGOS), a mesma conta do index.html. Precisa de: pip install cryptography
Na mao:  CHAVE_CODIGOS=... python robo/cofre.py ver evento
         CHAVE_CODIGOS=... python robo/cofre.py trancar evento arquivo.json
"""
import base64, hashlib, json, os, pathlib, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

RAIZ = pathlib.Path(__file__).resolve().parent.parent

def _aes():
    chave = os.environ.get("CHAVE_CODIGOS", "").strip()
    if len(chave) < 16:
        raise SystemExit("falta o segredo CHAVE_CODIGOS no repositorio (Settings > Secrets and variables > Actions)")
    return AESGCM(hashlib.sha256(("painel|" + chave).encode()).digest())

def abrir(nome):
    caixa = json.loads((RAIZ / f"{nome}.cripto.json").read_text())
    return json.loads(_aes().decrypt(base64.b64decode(caixa["iv"]), base64.b64decode(caixa["d"]), None))

def trancar(nome, dados):
    iv = os.urandom(12)
    d = _aes().encrypt(iv, json.dumps(dados, ensure_ascii=False).encode(), None)
    (RAIZ / f"{nome}.cripto.json").write_text(json.dumps({"v": 1, "iv": base64.b64encode(iv).decode(), "d": base64.b64encode(d).decode()}) + "\n")

if __name__ == "__main__":
    if sys.argv[1] == "ver":
        print(json.dumps(abrir(sys.argv[2]), ensure_ascii=False, indent=2))
    else:
        trancar(sys.argv[2], json.loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8")))
