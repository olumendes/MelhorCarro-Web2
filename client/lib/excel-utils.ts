import * as XLSX from "xlsx";

export interface CarData {
  id: string;
  nome: string;
  valor: string;
  km: string;
  localizacao: string;
  imagem: string;
  imagens?: string[]; // Array of up to 5 photos for OLX imports
  link: string;
  portal: string;
  ano?: string;
  info?: string;
  // Technical specification fields
  combustivel?: string;
  portas?: string;
  transmissao?: string;
  cor?: string;
  motor?: string;
  direcao?: string;
  tracao?: string;
  situacao?: string;
  versao?: string;
  tipo_veiculo?: string;
  historico?: boolean;
  vistoriado?: boolean;
  blindado?: boolean;
  aceita_troca?: boolean;
  // Detailed specification fields from OLX detail page
  potenciaMotor?: string;
  tipoDirecao?: string;
  cambio?: string;
  descricao?: string;
  palavrasProibidas?: string[];
  // Metadata fields
  likes?: number;
  dislikes?: number;
  tags?: string[];
  ignored?: boolean;
}

export const exportToCSV = (cars: CarData[]) => {
  const headers = [
    "Nome do Carro",
    "Valor",
    "KM",
    "Localização",
    "Portal",
    "Ano",
    "Potência do Motor",
    "Portas",
    "Direção",
    "Câmbio",
    "Tipo de Direção",
    "Combustível",
    "Link",
    "Imagem",
    "Info",
    "Descrição",
    "Palavras Proibidas",
    "Likes",
    "Dislikes",
    "Tags",
  ];

  const csvContent = [
    headers.join(","),
    ...cars.map((car) =>
      [
        `"${car.nome}"`,
        `"${car.valor}"`,
        `"${car.km}"`,
        `"${car.localizacao}"`,
        `"${car.portal}"`,
        `"${car.ano || ""}"`,
        `"${car.potenciaMotor || ""}"`,
        `"${car.portas || ""}"`,
        `"${car.direcao || ""}"`,
        `"${car.cambio || ""}"`,
        `"${car.tipoDirecao || ""}"`,
        `"${car.combustivel || ""}"`,
        `"${car.link}"`,
        `"${car.imagem}"`,
        `"${car.info || ""}"`,
        `"${car.descricao || ""}"`,
        `"${(car.palavrasProibidas || []).join(";")}"`,
        `"${car.likes || 0}"`,
        `"${car.dislikes || 0}"`,
        `"${(car.tags || []).join(";")}"`,
      ].join(","),
    ),
  ].join("\n");

  // Create and download CSV file
  const blob = new Blob(["\uFEFF" + csvContent], {
    type: "text/csv;charset=utf-8;",
  });
  const link = document.createElement("a");
  const url = URL.createObjectURL(blob);
  link.setAttribute("href", url);
  link.setAttribute(
    "download",
    `anuncios_carros_${new Date().toISOString().split("T")[0]}.csv`,
  );
  link.style.visibility = "hidden";
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

export const exportToExcel = (cars: CarData[]) => {
  // Create workbook and worksheet
  const workbook = XLSX.utils.book_new();

  // Prepare data for Excel
  const headers = [
    "Nome do Carro",
    "Valor",
    "KM",
    "Localização",
    "Portal",
    "Ano",
    "Potência do Motor",
    "Portas",
    "Direção",
    "Câmbio",
    "Tipo de Direção",
    "Combustível",
    "Link",
    "Imagem",
    "Info",
    "Descrição",
    "Palavras Proibidas",
    "Likes",
    "Dislikes",
    "Tags",
  ];

  const data = [
    headers,
    ...cars.map((car) => [
      car.nome,
      car.valor,
      car.km,
      car.localizacao,
      car.portal,
      car.ano || "",
      car.potenciaMotor || "",
      car.portas || "",
      car.direcao || "",
      car.cambio || "",
      car.tipoDirecao || "",
      car.combustivel || "",
      car.link,
      car.imagem,
      car.info || "",
      car.descricao || "",
      (car.palavrasProibidas || []).join(";"),
      car.likes || 0,
      car.dislikes || 0,
      (car.tags || []).join(";"),
    ]),
  ];

  // Create worksheet
  const worksheet = XLSX.utils.aoa_to_sheet(data);

  // Set column widths
  worksheet["!cols"] = [
    { width: 30 }, // Nome
    { width: 15 }, // Valor
    { width: 15 }, // KM
    { width: 20 }, // Localização
    { width: 15 }, // Portal
    { width: 10 }, // Ano
    { width: 15 }, // Potência do Motor
    { width: 10 }, // Portas
    { width: 12 }, // Direção
    { width: 12 }, // Câmbio
    { width: 15 }, // Tipo de Direção
    { width: 12 }, // Combustível
    { width: 40 }, // Link
    { width: 40 }, // Imagem
    { width: 30 }, // Info
    { width: 40 }, // Descrição
    { width: 20 }, // Palavras Proibidas
    { width: 10 }, // Likes
    { width: 10 }, // Dislikes
    { width: 20 }, // Tags
  ];

  // Add worksheet to workbook
  XLSX.utils.book_append_sheet(workbook, worksheet, "Carros");

  // Generate Excel file and download
  const excelBuffer = XLSX.write(workbook, { bookType: "xlsx", type: "array" });
  const blob = new Blob([excelBuffer], {
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  });

  const link = document.createElement("a");
  const url = URL.createObjectURL(blob);
  link.setAttribute("href", url);
  link.setAttribute(
    "download",
    `anuncios_carros_${new Date().toISOString().split("T")[0]}.xlsx`,
  );
  link.style.visibility = "hidden";
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

export const parseExcelFile = (file: File): Promise<CarData[]> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();

    reader.onload = (e) => {
      try {
        const data = e.target?.result;
        let workbook: XLSX.WorkBook;
        let jsonData: any[][] = [];

        if (file.name.toLowerCase().endsWith(".csv")) {
          // Handle CSV files
          const text = data as string;
          const lines = text.split("\n");

          if (lines.length < 2) {
            reject(
              new Error("Arquivo deve conter pelo menos uma linha de dados"),
            );
            return;
          }

          // Parse CSV manually
          jsonData = lines
            .map((line) =>
              line.split(",").map((cell) => cell.replace(/"/g, "").trim()),
            )
            .filter((row) => row.some((cell) => cell.length > 0));
        } else {
          // Handle Excel files (.xlsx, .xls)
          workbook = XLSX.read(data, { type: "array" });
          const sheetName = workbook.SheetNames[0];
          const worksheet = workbook.Sheets[sheetName];

          // Convert to array of arrays
          jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
        }

        if (jsonData.length < 2) {
          reject(
            new Error("Arquivo deve conter pelo menos uma linha de dados"),
          );
          return;
        }

        const headers = jsonData[0].map((h: string) =>
          (h || "").toString().trim().toLowerCase(),
        );
        const cars: CarData[] = [];

        for (let i = 1; i < jsonData.length; i++) {
          const row = jsonData[i];
          if (!row || row.every((cell: any) => !cell)) continue;

          const values = row.map((v: any) => (v || "").toString().trim());

          // Extract multiple images (foto1, foto2, ... foto5 for OLX format)
          const imagens: string[] = [];

          // Try different column name patterns and collect all image columns
          const photoPatterns = [
            /foto\d+/i,
            /imagem\d+/i,
            /photo\d+/i,
            /image\d+/i,
            /url.*foto/i,
            /url.*imagem/i,
            /url.*photo/i,
            /url.*image/i,
          ];

          // Find all columns that might contain photos
          const photoColumns: { index: number; header: string; sortKey: number }[] = [];
          headers.forEach((header, idx) => {
            // Check if header matches photo patterns
            const matchedPattern = photoPatterns.find(pattern => pattern.test(header));
            if (matchedPattern) {
              // Extract numeric suffix for sorting
              const numMatch = header.match(/\d+/);
              const sortKey = numMatch ? parseInt(numMatch[0]) : idx;
              photoColumns.push({ index: idx, header, sortKey });
            }
          });

          // Sort by numeric suffix to maintain order
          photoColumns.sort((a, b) => a.sortKey - b.sortKey);

          // Extract up to 5 images
          photoColumns.slice(0, 5).forEach((col) => {
            const photoUrl = values[col.index];
            if (photoUrl && photoUrl.trim() && (photoUrl.startsWith('http') || photoUrl.includes('.'))) {
              imagens.push(photoUrl);
            }
          });

          const car: CarData = {
            id: `imported-${i}-${Date.now()}`,
            nome:
              values[headers.indexOf("nome do carro")] ||
              values[headers.indexOf("nome")] ||
              values[headers.indexOf("título")] ||
              values[headers.indexOf("title")] ||
              `Carro ${i}`,
            valor:
              values[headers.indexOf("valor")] ||
              values[headers.indexOf("preço")] ||
              values[headers.indexOf("price")] ||
              "N/A",
            km:
              values[headers.indexOf("km")] ||
              values[headers.indexOf("quilometragem")] ||
              values[headers.indexOf("mileage")] ||
              "N/A",
            localizacao:
              values[headers.indexOf("localização")] ||
              values[headers.indexOf("local")] ||
              values[headers.indexOf("location")] ||
              values[headers.indexOf("cidade")] ||
              "N/A",
            portal:
              values[headers.indexOf("portal")] ||
              values[headers.indexOf("fonte")] ||
              values[headers.indexOf("source")] ||
              "OLX", // Default to OLX
            link:
              values[headers.indexOf("link")] ||
              values[headers.indexOf("url")] ||
              "#",
            imagem:
              imagens[0] ||
              values[headers.indexOf("imagem")] ||
              values[headers.indexOf("image")] ||
              values[headers.indexOf("foto")] ||
              "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=400&h=300&fit=crop",
            imagens: imagens.length > 0 ? imagens : undefined,
            ano:
              values[headers.indexOf("ano")] ||
              values[headers.indexOf("year")] ||
              undefined,
            info:
              values[headers.indexOf("info")] ||
              values[headers.indexOf("informações")] ||
              values[headers.indexOf("detalhes")] ||
              undefined,
            potenciaMotor:
              values[headers.indexOf("potência do motor")] ||
              values[headers.indexOf("potenciamotor")] ||
              values[headers.indexOf("motor power")] ||
              undefined,
            tipoDirecao:
              values[headers.indexOf("tipo de direção")] ||
              values[headers.indexOf("tipodirecao")] ||
              values[headers.indexOf("steering type")] ||
              undefined,
            cambio:
              values[headers.indexOf("câmbio")] ||
              values[headers.indexOf("cambio")] ||
              values[headers.indexOf("transmission")] ||
              undefined,
            descricao:
              values[headers.indexOf("descrição")] ||
              values[headers.indexOf("descricao")] ||
              values[headers.indexOf("description")] ||
              undefined,
            combustivel:
              values[headers.indexOf("combustível")] ||
              values[headers.indexOf("combustivel")] ||
              values[headers.indexOf("fuel")] ||
              undefined,
            portas:
              values[headers.indexOf("portas")] ||
              values[headers.indexOf("doors")] ||
              undefined,
            transmissao:
              values[headers.indexOf("transmissão")] ||
              values[headers.indexOf("transmissao")] ||
              undefined,
            likes: 0,
            dislikes: 0,
            tags: [],
            ignored: false,
          };

          cars.push(car);
        }

        resolve(cars);
      } catch (error) {
        reject(
          new Error("Erro ao processar arquivo: " + (error as Error).message),
        );
      }
    };

    reader.onerror = () => {
      reject(new Error("Erro ao ler arquivo"));
    };

    // Read file based on type
    if (file.name.toLowerCase().endsWith(".csv")) {
      reader.readAsText(file);
    } else {
      // For Excel files (.xlsx, .xls)
      reader.readAsArrayBuffer(file);
    }
  });
};

// Mock data generator for demonstration
export const generateMockData = (count: number = 50): CarData[] => {
  const marcas = [
    "Honda",
    "Toyota",
    "Volkswagen",
    "Ford",
    "Hyundai",
    "Chevrolet",
    "Nissan",
    "Renault",
  ];
  const modelos = [
    "Civic",
    "Corolla",
    "Jetta",
    "Ka",
    "HB20",
    "Onix",
    "March",
    "Sandero",
  ];
  const anos = [
    "2014",
    "2015",
    "2016",
    "2017",
    "2018",
    "2019",
    "2020",
    "2021",
    "2022",
    "2023",
  ];
  const tipos = ["Sedan", "Hatch", "SUV", "Crossover"];
  const portais = [
    "OLX",
    "Webmotors",
    "Mercado Livre",
    "Localiza",
    "Unidas",
    "Seminovos",
  ];
  const cidades = [
    "Belo Horizonte",
    "Contagem",
    "Betim",
    "Nova Lima",
    "Ribeirão das Neves",
  ];

  const images = [
    "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1550355291-bbee04a92027?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1493238792000-8113da705763?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1486326658981-ed68abe5868e?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1590362891991-f776e747a588?w=400&h=300&fit=crop",
    "https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=400&h=300&fit=crop",
  ];

  return Array.from({ length: count }, (_, i) => {
    const marca = marcas[Math.floor(Math.random() * marcas.length)];
    const modelo = modelos[Math.floor(Math.random() * modelos.length)];
    const ano = anos[Math.floor(Math.random() * anos.length)];
    const tipo = tipos[Math.floor(Math.random() * tipos.length)];
    const preco = Math.floor(Math.random() * 80000) + 20000;
    const km = Math.floor(Math.random() * 100000) + 10000;
    const cidade = cidades[Math.floor(Math.random() * cidades.length)];
    const portal = portais[Math.floor(Math.random() * portais.length)];
    const imagem = images[Math.floor(Math.random() * images.length)];

    return {
      id: `mock-${i}`,
      nome: `${marca} ${modelo} ${ano} ${tipo}`,
      valor: `R$ ${preco.toLocaleString("pt-BR")}`,
      km: `${km.toLocaleString("pt-BR")} km`,
      localizacao: `${cidade}, MG`,
      portal,
      link: "#",
      imagem,
      ano,
      info: `${tipo} ${ano} em excelente estado`,
      likes: 0,
      dislikes: 0,
      tags: [],
      ignored: false,
    };
  });
};
