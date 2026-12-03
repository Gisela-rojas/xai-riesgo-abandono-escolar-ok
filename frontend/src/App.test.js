
import { render, screen } from '@testing-library/react';
import App from './App';

test('muestra la pantalla de inicio de sesión', () => {
  render(<App />);

  expect(
    screen.getByRole('heading', { name: /iniciar sesión/i })
  ).toBeInTheDocument();

  expect(screen.getByText(/sistema xai de riesgo de abandono escolar/i))
    .toBeInTheDocument();
});
