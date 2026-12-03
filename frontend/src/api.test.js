import { cargarEstudiantes } from "./api";

describe("cargarEstudiantes", () => {
  const fetchOriginal = global.fetch;

  afterEach(() => {
    if (fetchOriginal) {
      global.fetch = fetchOriginal;
    } else {
      delete global.fetch;
    }
  });

  test("muestra el mensaje de validación devuelto por el backend", async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: false,
      json: async () => ({ detail: "El archivo supera el límite permitido." }),
    });

    await expect(cargarEstudiantes(new File(["datos"], "datos.csv")))
      .rejects.toThrow("El archivo supera el límite permitido.");
  });

  test("muestra un mensaje de conexión cuando la petición no llega al backend", async () => {
    global.fetch = jest.fn().mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(cargarEstudiantes(new File(["datos"], "datos.csv")))
      .rejects.toThrow("No se pudo conectar con el servidor.");
  });
});
