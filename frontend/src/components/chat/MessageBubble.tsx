import ReactMarkdown from "react-markdown";
import { Bot, User } from "lucide-react";
import type { Message } from "@/store/chatStore";
import { ProductCard } from "./ProductCard";

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";

  return (
    <div
      className={`flex w-full gap-3 animate-fade-up ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >
      {!isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-primary to-primary-glow text-primary-foreground shadow-[var(--shadow-glow)]">
          <Bot className="h-4 w-4" />
        </div>
      )}

      <div
        className={`flex max-w-[85%] flex-col gap-3 ${
          isUser ? "items-end" : "items-start"
        }`}
      >
        <div
          className={`rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
            isUser
              ? "bg-primary text-primary-foreground rounded-br-sm"
              : "bg-card text-card-foreground border border-border rounded-bl-sm"
          }`}
        >
          <div className="prose prose-sm prose-invert max-w-none [&>*]:my-1 [&_a]:text-primary [&_a]:underline">
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        </div>

        {message.products && message.products.length > 0 && (
          <div className="grid w-full grid-cols-2 gap-3 sm:grid-cols-2 md:grid-cols-3">
            {message.products.map((p, i) => (
              <ProductCard key={`${p.product_url}-${i}`} product={p} />
            ))}
          </div>
        )}
      </div>

      {isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-secondary text-secondary-foreground">
          <User className="h-4 w-4" />
        </div>
      )}
    </div>
  );
}
