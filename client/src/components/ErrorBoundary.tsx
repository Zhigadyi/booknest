import { Component } from 'react';
import type { ReactNode } from 'react';
import { ErrorBox } from './ErrorBox';

interface ErrorBoundaryProps {
  children: ReactNode;
}
interface ErrorBoundaryState {
  failed: boolean;
}

// Единственный класс в проекте: границы ошибок пока нельзя написать хуками
export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { failed: false };

  static getDerivedStateFromError(): ErrorBoundaryState {
    return { failed: true };
  }

  render() {
    if (this.state.failed) {
      return <ErrorBox title="Интерфейс сломался" hint="Обновите страницу. Если ошибка повторяется — сообщите нам." />;
    }
    return this.props.children;
  }
}
