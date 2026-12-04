// Конфигурация без внешних зависимостей: только встроенные правила ESLint
export default [
  {
    files: ['src/**/*.js', 'tests/**/*.js', 'scripts/**/*.mjs'],
    languageOptions: {
      ecmaVersion: 2023,
      sourceType: 'module',
      globals: {
        document: 'readonly', localStorage: 'readonly', window: 'readonly',
        console: 'readonly', process: 'readonly', URL: 'readonly', location: 'readonly',
        fetch: 'readonly', AbortController: 'readonly', URLSearchParams: 'readonly', DOMException: 'readonly',
        setTimeout: 'readonly', clearTimeout: 'readonly', globalThis: 'readonly', Option: 'readonly', Response: 'readonly',
      },
    },
    rules: {
      'no-undef': 'error', 'no-unused-vars': 'error', 'no-var': 'error',
      'prefer-const': 'error', eqeqeq: 'error', 'no-console': 'error',
      'no-implicit-globals': 'error', 'no-param-reassign': 'error',
      'no-restricted-properties': ['error',
        { property: 'innerHTML', message: 'Используйте textContent' },
        { property: 'outerHTML', message: 'Используйте textContent' }],
    },
  },
  {
    // fetch разрешён только в слое API
    files: ['src/**/*.js'],
    ignores: ['src/api/**'],
    rules: { 'no-restricted-globals': ['error', 'fetch', 'XMLHttpRequest'] },
  },
  {
    // lib/ не знает о DOM и хранилище
    files: ['src/lib/**/*.js'],
    rules: {
      'no-restricted-globals': ['error', 'document', 'window', 'localStorage', 'fetch'],
    },
  },
  {
    // серверный скрипт может писать в консоль
    files: ['scripts/**/*.mjs'],
    rules: { 'no-console': 'off' },
  },
];
