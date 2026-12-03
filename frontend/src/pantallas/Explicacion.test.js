import { render, screen, waitFor, within } from "@testing-library/react";
import Explicacion from "./Explicacion";
import { obtenerExplicacion } from "../api";

jest.mock("../api", () => ({
  enviarFeedback: jest.fn(),
  obtenerExplicacion: jest.fn(),
}));

jest.mock("./Dashboard", () => ({
  nivelDe: jest.fn(() => "alto"),
}));

test("muestra cuatro motivos cuando hay cuatro factores válidos", async () => {
  obtenerExplicacion.mockResolvedValue({
    id_estudiante: 121,
    nivel: "alto",
    puntaje: 100,
    factores: [
      { nombre: "Asistencia baja", descripcion: "Asistió poco", aporte: 3.7 },
      { nombre: "Faltas seguidas", descripcion: "Ausencias consecutivas", aporte: 2.6 },
      { nombre: "Promedio académico bajo", descripcion: "Promedio bajo", aporte: 1.2 },
      { nombre: "Cursos desaprobados", descripcion: "Tiene cursos desaprobados", aporte: 0.8 },
    ],
  });

  render(
    <Explicacion
      estudiante={{ id_estudiante: 121, puntaje: 100 }}
      irADashboard={jest.fn()}
    />
  );

  const titulo = await screen.findByText("MOTIVOS PRINCIPALES");
  await waitFor(() => {
    expect(within(titulo.parentElement).getByText("4")).toBeInTheDocument();
  });

  expect(screen.getByText("Asistencia baja")).toBeInTheDocument();
  expect(screen.getByText("Faltas seguidas")).toBeInTheDocument();
  expect(screen.getByText("Promedio académico bajo")).toBeInTheDocument();
  expect(screen.getByText("Tiene cursos desaprobados")).toBeInTheDocument();
});
