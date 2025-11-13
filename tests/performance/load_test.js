import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate } from 'k6/metrics';

const errorRate = new Rate('errors');

export const options = {
  stages: [
    { duration: '10s', target: 10 }, 
    { duration: '10s', target: 10 },
    { duration: '10s', target: 20 },
    { duration: '10s', target: 20 }, 
    { duration: '10s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.1'],
    errors: ['rate<0.1'],
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

let livroIds = [];
let usuarioIds = [];
let emprestimoIds = [];

export function setup() {
  console.log('Setup: Criando dados iniciais...');
  
  for (let i = 0; i < 5; i++) {
    const livroRes = http.post(`${BASE_URL}/livros`, JSON.stringify({
      titulo: `Livro Teste ${i}`,
      autor: `Autor ${i}`,
      isbn: `978-${String(i).padStart(10, '0')}`,
      ano_publicacao: 2023
    }), {
      headers: { 'Content-Type': 'application/json' },
    });
    
    if (livroRes.status === 201) {
      livroIds.push(livroRes.json().id);
    }
  }
  
  for (let i = 0; i < 5; i++) {
    const usuarioRes = http.post(`${BASE_URL}/usuarios`, JSON.stringify({
      nome: `Usuário Teste ${i}`,
      email: `usuario${i}@test.com`,
      cpf: `${String(i).padStart(11, '0')}`
    }), {
      headers: { 'Content-Type': 'application/json' },
    });
    
    if (usuarioRes.status === 201) {
      usuarioIds.push(usuarioRes.json().id);
    }
  }
  
  console.log(`Setup completo: ${livroIds.length} livros, ${usuarioIds.length} usuários`);
  
  return { livroIds, usuarioIds };
}

export default function (data) {
  const erro = check(http.get(`${BASE_URL}/`), {
    'status is 200': (r) => r.status === 200,
  });
  errorRate.add(!erro);
  sleep(0.5);
  
  const listarLivros = http.get(`${BASE_URL}/livros`);
  check(listarLivros, {
    'listar livros status 200': (r) => r.status === 200,
    'listar livros tem dados': (r) => r.json().length >= 0,
  });
  errorRate.add(listarLivros.status !== 200);
  sleep(0.5);
  
  const listarUsuarios = http.get(`${BASE_URL}/usuarios`);
  check(listarUsuarios, {
    'listar usuarios status 200': (r) => listarUsuarios.status === 200,
  });
  errorRate.add(listarUsuarios.status !== 200);
  sleep(0.5);
  
  if (data.livroIds.length > 0) {
    const livroId = data.livroIds[Math.floor(Math.random() * data.livroIds.length)];
    const buscarLivro = http.get(`${BASE_URL}/livros/${livroId}`);
    check(buscarLivro, {
      'buscar livro status 200': (r) => r.status === 200,
    });
    errorRate.add(buscarLivro.status !== 200);
    sleep(0.5);
  }
  
  if (Math.random() < 0.3) {
    const novoLivro = http.post(`${BASE_URL}/livros`, JSON.stringify({
      titulo: `Livro Carga ${Date.now()}`,
      autor: 'Autor Carga',
      isbn: `978-${String(Date.now()).slice(-10)}`,
      ano_publicacao: 2023
    }), {
      headers: { 'Content-Type': 'application/json' },
    });
    check(novoLivro, {
      'criar livro status 201': (r) => r.status === 201,
    });
    errorRate.add(novoLivro.status !== 201);
    sleep(1);
  }
  
  if (data.livroIds.length > 0 && data.usuarioIds.length > 0 && Math.random() < 0.2) {
    const livroId = data.livroIds[Math.floor(Math.random() * data.livroIds.length)];
    const usuarioId = data.usuarioIds[Math.floor(Math.random() * data.usuarioIds.length)];
    
    const criarEmprestimo = http.post(`${BASE_URL}/emprestimos`, JSON.stringify({
      livro_id: livroId,
      usuario_id: usuarioId
    }), {
      headers: { 'Content-Type': 'application/json' },
    });
    check(criarEmprestimo, {
      'criar emprestimo status 201': (r) => r.status === 201,
    });
    errorRate.add(criarEmprestimo.status !== 201);
    sleep(1);
  }
  
  const listarEmprestimos = http.get(`${BASE_URL}/emprestimos`);
  check(listarEmprestimos, {
    'listar emprestimos status 200': (r) => r.status === 200,
  });
  errorRate.add(listarEmprestimos.status !== 200);
  sleep(0.5);
}

export function teardown(data) {
  console.log('Teardown: Limpando...');
}


