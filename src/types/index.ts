export interface RGBColor {
  r: number;
  g: number;
  b: number;
  a: number;
}

export interface Color {
  id: string;
  hex: string;
  rgb: RGBColor;
  name?: string;
  createdAt: number;
}

export interface ColorScheme {
  id: string;
  name: string;
  colors: Color[];
  createdAt: number;
  updatedAt: number;
}

export interface ImageColorResult {
  imagePath: string;
  dominantColors: Color[];
  allColors: Color[];
}
