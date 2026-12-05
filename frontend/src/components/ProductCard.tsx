import type { Product } from "../types/product";

interface ProductCardProps {
  product: Product;
  onAskSupport: (productName: string) => void;
}

const priceFormatter = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

export function ProductCard({ product, onAskSupport }: ProductCardProps) {
  return (
    <article className="product-card">
      <div className="product-media">
        <img
          src={product.image}
          alt={product.name}
          className="product-image"
          loading="lazy"
        />
      </div>

      <div className="product-body">
        <div className="product-meta-row">
          <span className="product-category">{product.category}</span>
          <span className="product-price">
            {priceFormatter.format(product.price)}
          </span>
        </div>

        <h3 className="product-title">{product.name}</h3>
        <p className="product-tagline">{product.tagline}</p>

        <div className="product-footer">
          <span className="product-sku">{product.sku}</span>
          <button
            type="button"
            className="product-support-link"
            onClick={() => onAskSupport(product.name)}
          >
            Ask support &rarr;
          </button>
        </div>
      </div>
    </article>
  );
}
