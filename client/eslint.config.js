import js from '@eslint/js';
import globals from 'globals';
import reactHooks from 'eslint-plugin-react-hooks';
import tseslint from 'typescript-eslint';

// Направление зависимостей: app → pages → features → shared; api зависит только от shared.
// Нарушение (например, shared импортирует features) ломает линтер.
function layerRules() {
  const ban = (files, groups) => ({
    files,
    rules: { 'no-restricted-imports': ['error', { patterns: groups.map((group) => ({ group: [group], message: 'Нарушено направление зависимостей слоёв' })) }] },
  });
  return [
    ban(['src/shared/**/*.{ts,tsx}'], ['**/api/**', '**/features/**', '**/pages/**', '**/app/**']),
    ban(['src/api/**/*.{ts,tsx}'], ['**/features/**', '**/pages/**', '**/app/**']),
    ban(['src/features/**/*.{ts,tsx}'], ['**/pages/**', '**/app/**']),
    ban(['src/pages/**/*.{ts,tsx}'], ['**/app/**']),
  ];
}

export default tseslint.config(
  { ignores: ['dist'] },
  {
    files: ['**/*.{ts,tsx}'],
    extends: [js.configs.recommended, ...tseslint.configs.recommended],
    languageOptions: { ecmaVersion: 2022, globals: globals.browser },
    plugins: { 'react-hooks': reactHooks },
    rules: {
      ...reactHooks.configs.recommended.rules,
      '@typescript-eslint/no-explicit-any': 'error',
      'no-restricted-syntax': [
        'error',
        { selector: "JSXAttribute[name.name='key'] Identifier[name='index']", message: 'key={index} запрещён' },
        { selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']", message: 'dangerouslySetInnerHTML запрещён' },
      ],
    },
  },
  ...layerRules(),
  {
    // компоненты не обращаются к document/window/fetch напрямую
    files: ['src/**/*.tsx'],
    ignores: ['src/main.tsx'], // точка входа монтирует приложение в #root
    rules: { 'no-restricted-globals': ['error', 'document', 'window', 'fetch', 'localStorage'] },
  },
);
