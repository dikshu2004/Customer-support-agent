import productChargerImg from "../assets/products/product-charger.jpg";
import productEarbudsImg from "../assets/products/product-earbuds.jpg";
import productHeadphonesImg from "../assets/products/product-headphones.jpg";
import productLaptopImg from "../assets/products/product-laptop.jpg";
import productPhoneImg from "../assets/products/product-phone.jpg";
import type { CategoryShowcase, Product, ProductCategory } from "../types/product";

export const PRODUCT_CATEGORIES: ProductCategory[] = [
  "Smartphones",
  "Laptops",
  "Headphones",
  "Accessories",
];

export const CATEGORY_SHOWCASE: CategoryShowcase[] = [
  { category: "Smartphones", image: productPhoneImg },
  { category: "Laptops", image: productLaptopImg },
  { category: "Headphones", image: productHeadphonesImg },
  { category: "Accessories", image: productChargerImg },
];

/**
 * Sample storefront catalog kept decoupled from UI components
 * so it can later be hydrated from PostgreSQL via an API endpoint.
 */
export const PRODUCTS: Product[] = [
  {
    id: "ne-phone-pro",
    sku: "NE-PHN-001",
    name: "North Phone Pro",
    category: "Smartphones",
    price: 699,
    tagline: "6.3\" LTPO OLED, titanium frame, 48MP camera system",
    image: productPhoneImg,
    badge: "Flagship",
  },
  {
    id: "ne-laptop-air",
    sku: "NE-LAP-001",
    name: "North Laptop Air",
    category: "Laptops",
    price: 899,
    tagline: "14\" precision display, 16GB memory, 18-hour battery",
    image: productLaptopImg,
    badge: "Best Seller",
  },
  {
    id: "ne-earbuds",
    sku: "NE-AUD-001",
    name: "North Earbuds",
    category: "Headphones",
    price: 129,
    tagline: "Active noise cancellation, spatial audio, wireless case",
    image: productEarbudsImg,
    badge: "New",
  },
  {
    id: "ne-pulse-anc",
    sku: "NE-AUD-002",
    name: "North Studio Headphones",
    category: "Headphones",
    price: 299,
    tagline: "Adaptive ANC, 40mm acoustic drivers, 40-hour battery",
    image: productHeadphonesImg,
  },
  {
    id: "ne-gan-charger",
    sku: "NE-ACC-001",
    name: "North 140W GaN Charger",
    category: "Accessories",
    price: 79,
    tagline: "Dual USB-C PD 3.1 ports with braided 2m cable",
    image: productChargerImg,
  },
  {
    id: "ne-phone-air",
    sku: "NE-PHN-002",
    name: "North Phone Air",
    category: "Smartphones",
    price: 549,
    tagline: "6.1\" OLED display, all-day battery, aerospace aluminum",
    image: productPhoneImg,
  },
];
