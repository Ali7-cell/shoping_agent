import { Star, ExternalLink } from "lucide-react";
import type { Product } from "@/store/chatStore";

export function ProductCard({ product }: { product: Product }) {
  const hasDiscount =
    product.discount_percent && product.discount_percent > 0;

  return (
    <a
      href={product.product_url}
      target="_blank"
      rel="noopener noreferrer"
      className="group relative flex flex-col overflow-hidden rounded-xl border border-border bg-card transition-smooth hover:border-primary/60 hover:shadow-[var(--shadow-glow)]"
      style={{ transition: "var(--transition-smooth)" }}
    >
      <div className="relative aspect-square overflow-hidden bg-muted">
        {product.image_url ? (
          <img
            src={product.image_url}
            alt={product.name}
            loading="lazy"
            className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
            onError={(e) => {
              (e.currentTarget as HTMLImageElement).style.display = "none";
            }}
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-muted-foreground text-xs">
            No image
          </div>
        )}
        {hasDiscount && (
          <span className="absolute left-2 top-2 rounded-full bg-destructive px-2 py-0.5 text-[10px] font-bold text-destructive-foreground">
            -{product.discount_percent}%
          </span>
        )}
        <span className="absolute right-2 top-2 rounded-full bg-background/80 px-2 py-0.5 text-[10px] font-medium text-foreground backdrop-blur">
          {product.source}
        </span>
      </div>

      <div className="flex flex-1 flex-col gap-2 p-3">
        <h4 className="line-clamp-2 text-sm font-medium text-foreground">
          {product.name}
        </h4>

        <div className="flex items-baseline gap-2">
          <span className="text-base font-bold text-primary">
            Rs {product.price.toLocaleString()}
          </span>
          {product.original_price && product.original_price > product.price && (
            <span className="text-xs text-muted-foreground line-through">
              Rs {product.original_price.toLocaleString()}
            </span>
          )}
        </div>

        <div className="mt-auto flex items-center justify-between text-xs text-muted-foreground">
          {product.rating ? (
            <span className="flex items-center gap-1">
              <Star className="h-3 w-3 fill-warning text-warning" />
              {product.rating.toFixed(1)}
              {product.reviews_count ? (
                <span className="opacity-70">({product.reviews_count})</span>
              ) : null}
            </span>
          ) : (
            <span />
          )}
          <span className="flex items-center gap-1 text-primary opacity-80 group-hover:opacity-100">
            View <ExternalLink className="h-3 w-3" />
          </span>
        </div>
      </div>
    </a>
  );
}
