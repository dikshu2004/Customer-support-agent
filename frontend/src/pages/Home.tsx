import { ProductGrid } from "../components/ProductGrid";
import { PRODUCT_CATEGORIES, PRODUCTS } from "../data/products";

interface HomeProps {
  onOpenSupport: (prefillMessage?: string) => void;
}

export function Home({ onOpenSupport }: HomeProps) {
  return (
    <div className="home-page">
      <section className="hero-section">
        <div className="container">
          <div className="hero-inner">
            <p className="hero-eyebrow">North Electronics Store</p>
            <h1 className="hero-title">
              Minimalist hardware, backed by instant support.
            </h1>
            <p className="hero-description">
              Explore smartphones, laptops, headphones, and accessories from
              North Electronics, or open Customer Support for help with orders,
              returns, and store policies.
            </p>
            <div className="hero-actions">
              <button
                type="button"
                className="btn-primary"
                onClick={() => onOpenSupport()}
              >
                Open Customer Support
              </button>
              <button
                type="button"
                className="btn-secondary"
                onClick={() =>
                  document
                    .getElementById("shop")
                    ?.scrollIntoView({ behavior: "smooth", block: "start" })
                }
              >
                Browse Products
              </button>
            </div>
          </div>
        </div>
      </section>

      <ProductGrid
        products={PRODUCTS}
        categories={PRODUCT_CATEGORIES}
        onAskSupport={(productName) =>
          onOpenSupport(`I have a question about the ${productName}.`)
        }
      />
    </div>
  );
}
