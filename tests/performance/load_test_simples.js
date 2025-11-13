import http from 'k6/http';
import { check, sleep } from 'k6';

// Configuração simples: 10 usuários por 30 segundos
export const options = {
  vus: 10,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.1'],
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

export default function () {
  // Teste 1: Root endpoint
  const root = http.get(`${BASE_URL}/`);
  check(root, {
    'root status 200': (r) => r.status === 200,
  });
  sleep(1);
  
  // Teste 2: Listar livros
  const livros = http.get(`${BASE_URL}/livros`);
  check(livros, {
    'listar livros status 200': (r) => r.status === 200,
  });
  sleep(1);
  
  // Teste 3: Listar usuários
  const usuarios = http.get(`${BASE_URL}/usuarios`);
  check(usuarios, {
    'listar usuarios status 200': (r) => r.status === 200,
  });
  sleep(1);
  
  // Teste 4: Criar livro
  const novoLivro = http.post(`${BASE_URL}/livros`, JSON.stringify({
    titulo: `Livro Carga ${Date.now()}`,
    autor: 'Autor Teste',
    isbn: `978-${String(Date.now()).slice(-10)}`,
    ano_publicacao: 2023
  }), {
    headers: { 'Content-Type': 'application/json' },
  });
  check(novoLivro, {
    'criar livro status 201': (r) => r.status === 201,
  });
  sleep(1);
  
  // Teste 5: Listar empréstimos
  const emprestimos = http.get(`${BASE_URL}/emprestimos`);
  check(emprestimos, {
    'listar emprestimos status 200': (r) => r.status === 200,
  });
  sleep(1);
}



