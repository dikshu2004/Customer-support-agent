import { useState } from "react";
import type { Product, ProductCategory } from "../types/product";
import { ProductCard } from "./ProductCard";

interface ProductGridProps {
  products: Product[];
  categories: ProductCategory[];
  onAskSupport: (productName: string) => void;
}

export function ProductGrid({
  products,
  categories,
  onAskSupport,
}: ProductGridProps) {
  const [selectedCategory, setSelectedCategory] = useState<
    ProductCategory | "All"
  >("All");

  const visibleProducts =
    selectedCategory === "All"
      ? products
      : products.filter((item) => item.category === selectedCategory);

  return (
    <section id="shop" className="shop-section container">
      <div className="section-header-row">
        <h2 className="section-title">Products</h2>

        <div
          className="category-filter"
          role="tablist"
          aria-label="Product categories"
        >
          <button
            type="button"
            role="tab"
            aria-selected={selectedCategory === "All"}
            className={`filter-pill ${
              selectedCategory === "All" ? "is-active" : ""
            }`}
            onClick={() => setSelectedCategory("All")}
          >
            All
          </button>
          {categories.map((category) => (
            <button
              key={category}
              type="button"
              role="tab"
              aria-selected={selectedCategory === category}
              className={`filter-pill ${
                selectedCategory === category ? "is-active" : ""
              }`}
              onClick={() => setSelectedCategory(category)}
            >
              {category}
            </button>
          ))}
        </div>
      </div>

      <div className="product-grid">
        {visibleProducts.map((product) => (
          <ProductCard
            key={product.id}
            product={product}
            onAskSupport={onAskSupport}
          />
        ))}
      </div>
    </section>
  );
}
