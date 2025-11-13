# Testes de Carga com k6

## Instalação do k6

### macOS
```bash
brew install k6
```

### Linux
```bash
sudo gpg -k
sudo gpg --no-default-keyring --keyring /usr/share/keyrings/k6-archive-keyring.gpg --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69
echo "deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main" | sudo tee /etc/apt/sources.list.d/k6.list
sudo apt-get update
sudo apt-get install k6
```

### Windows
```bash
choco install k6
```

## Executar Teste de Carga

### 1. Iniciar a API primeiro
```bash
python main.py
```

### 2. Executar teste de carga
```bash
k6 run tests/performance/load_test.js
```

### 3. Com URL customizada
```bash
k6 run -e BASE_URL=http://localhost:8000 tests/performance/load_test.js
```

## Configuração do Teste

O teste está configurado para:
- **Ramp up:** 10 usuários em 10s
- **Mantém:** 10 usuários por 30s
- **Ramp up:** 20 usuários em 10s
- **Mantém:** 20 usuários por 30s
- **Ramp down:** volta a 0 em 10s

**Total:** ~90 segundos de teste

## Thresholds (Limites)

- 95% das requisições devem ser < 500ms
- Taxa de erro < 10%

## Métricas Coletadas

- Requisições por segundo (RPS)
- Tempo de resposta (p50, p95, p99)
- Taxa de erro
- Requisições falhadas

## Exemplo de Saída

```
✓ status is 200
✓ listar livros status 200
✓ listar usuarios status 200
✓ buscar livro status 200

checks.........................: 95.00% ✓ 380       ✗ 20
data_received..................: 1.2 MB 13 kB/s
data_sent......................: 150 kB 1.6 kB/s
http_req_duration..............: avg=45ms   min=12ms   med=38ms   max=250ms   p(95)=120ms
http_req_failed................: 2.00%  ✗ 8
iterations.....................: 100
vus............................: 1      min=1      max=20
```



