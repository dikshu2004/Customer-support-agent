export type ProductCategory =
  | "Smartphones"
  | "Laptops"
  | "Headphones"
  | "Accessories";

export interface CategoryShowcase {
  category: ProductCategory;
  image: string;
}

export interface Product {
  id: string;
  sku: string;
  name: string;
  category: ProductCategory;
  price: number;
  tagline: string;
  image: string;
  badge?: string;
}
