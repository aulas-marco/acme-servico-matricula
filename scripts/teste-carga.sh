#!/usr/bin/env bash
# Inicia o serviço localmente, executa o teste de carga e encerra o serviço.
#
# Uso: scripts/teste-carga.sh [curto|completo]
#   curto     50 sessões, 10 novas por segundo, 15 segundos (padrão)
#   completo  5.800 sessões, 100 novas por segundo, 10 minutos
#
# O código de saída é o do teste de carga: 0 quando a meta do percentil 95
# e o limite de falhas são atingidos e 1 quando não são. O código 2 indica
# que o teste não chegou a executar.
set -euo pipefail

MODO="${1:-curto}"
PORTA="${ACME_PORTA:-8000}"
cd "$(dirname "$0")/.."

case "$MODO" in
  curto)    SESSOES=50;   TAXA=10;  DURACAO=15s; DISTRIBUICAO=() ;;
  completo) SESSOES=5800; TAXA=100; DURACAO=10m; DISTRIBUICAO=(--processes -1) ;;
  *) echo "Modo desconhecido: $MODO (use curto ou completo)"; exit 2 ;;
esac

mkdir -p carga/resultados
PREFIXO="carga/resultados/execucao-$MODO-$(date +%Y%m%d-%H%M%S)"

if curl -sf "http://localhost:$PORTA/saude" > /dev/null 2>&1 || lsof -nP -iTCP:"$PORTA" -sTCP:LISTEN > /dev/null 2>&1; then
  echo "A porta $PORTA já está em uso. Encerre o processo ou defina outra porta em ACME_PORTA."
  exit 2
fi

uvicorn servico_matricula.principal:app --port "$PORTA" --log-level warning &
PID_SERVICO=$!
trap 'kill $PID_SERVICO 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
  curl -sf "http://localhost:$PORTA/saude" > /dev/null && break
  sleep 0.5
done
if ! kill -0 "$PID_SERVICO" 2>/dev/null || ! curl -sf "http://localhost:$PORTA/saude" > /dev/null; then
  echo "O serviço não respondeu na porta $PORTA."
  exit 2
fi

echo "Teste de carga em modo $MODO: $SESSOES sessões, $TAXA novas por segundo, duração de $DURACAO"
locust -f carga/locustfile.py --headless \
  --host "http://localhost:$PORTA" \
  --users "$SESSOES" --spawn-rate "$TAXA" --run-time "$DURACAO" \
  "${DISTRIBUICAO[@]}" \
  --csv "$PREFIXO" --html "$PREFIXO.html" \
  --only-summary
