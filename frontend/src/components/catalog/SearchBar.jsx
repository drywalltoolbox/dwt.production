import { useId, useState } from 'react';
import { Loader2, Search, X } from 'lucide-react';
import './product-search-bar.css';

function formatPrice(product) {
  const price = Number(product?.price ?? product?.min_price ?? 0);
  return Number.isFinite(price) && price > 0 ? `$${price.toFixed(2)}` : 'View product';
}

export default function SearchBar({
  placeholder = 'Search products...',
  value = '',
  onChange = () => {},
  suggestions = [],
  loading = false,
  onSelectSuggestion,
  onSubmit,
  onClear,
}) {
  const listboxId = useId();
  const [activeSuggestionIndex, setActiveSuggestionIndex] = useState(-1);
  const [suggestionsDismissed, setSuggestionsDismissed] = useState(false);
  const hasQuery = Boolean(value.trim());
  const showSuggestions = hasQuery && !suggestionsDismissed && (loading || suggestions.length > 0);
  const activeIndex = showSuggestions && activeSuggestionIndex >= 0 && activeSuggestionIndex < suggestions.length
    ? activeSuggestionIndex
    : -1;
  const selectSuggestion = (product) => {
    setActiveSuggestionIndex(-1);
    onSelectSuggestion?.(product);
  };

  return (
    <div className="dtb-product-search">
      <div className="dtb-product-search__field">
        <Search size={20} className="dtb-product-search__icon" aria-hidden="true" />
        <input
          type="text"
          placeholder={placeholder}
          value={value}
          onChange={(event) => {
            setActiveSuggestionIndex(-1);
            setSuggestionsDismissed(false);
            onChange(event);
          }}
          onKeyDown={(event) => {
            if (event.key === 'ArrowDown' && suggestions.length > 0) {
              event.preventDefault();
              setSuggestionsDismissed(false);
              setActiveSuggestionIndex((current) => (
                current < 0 || current >= suggestions.length - 1 ? 0 : current + 1
              ));
            } else if (event.key === 'ArrowUp' && suggestions.length > 0) {
              event.preventDefault();
              setSuggestionsDismissed(false);
              setActiveSuggestionIndex((current) => (
                current <= 0 || current >= suggestions.length ? suggestions.length - 1 : current - 1
              ));
            } else if (event.key === 'Enter') {
              event.preventDefault();
              if (activeIndex >= 0) selectSuggestion(suggestions[activeIndex]);
              else onSubmit?.(value);
            } else if (event.key === 'Escape') {
              setActiveSuggestionIndex(-1);
              setSuggestionsDismissed(true);
            }
          }}
          className="dtb-product-search__input"
          aria-label={placeholder}
          role="combobox"
          aria-autocomplete="list"
          aria-expanded={showSuggestions}
          aria-controls={showSuggestions ? listboxId : undefined}
          aria-activedescendant={activeIndex >= 0 ? `${listboxId}-option-${activeIndex}` : undefined}
          aria-busy={loading || undefined}
          autoComplete="off"
        />
        {hasQuery && (
          <button type="button" className="dtb-product-search__clear" onClick={() => { setActiveSuggestionIndex(-1); setSuggestionsDismissed(false); onClear?.(); }} aria-label="Clear product search">
            <X size={16} aria-hidden="true" />
          </button>
        )}
        {showSuggestions && (
          <div id={listboxId} className="dtb-product-search__suggestions" role="listbox" aria-label="Product search suggestions">
            {loading ? (
              <div className="dtb-product-search__state"><Loader2 size={16} className="animate-spin" /> Searching products...</div>
            ) : suggestions.map((product, index) => (
              <div
                id={`${listboxId}-option-${index}`}
                key={product.id || product.slug || product.sku}
                className={`dtb-product-search__suggestion${activeIndex === index ? ' is-active' : ''}`}
                onMouseDown={(event) => event.preventDefault()}
                onMouseEnter={() => setActiveSuggestionIndex(index)}
                onClick={() => selectSuggestion(product)}
                role="option"
                aria-selected={activeIndex === index}
              >
                <span className="dtb-product-search__thumb">
                  {product.image ? <img src={product.image} alt="" /> : null}
                </span>
                <span className="dtb-product-search__meta">
                  <span className="dtb-product-search__name">{product.name}</span>
                  <span className="dtb-product-search__detail">{[product.brand, product.sku].filter(Boolean).join(' · ')}</span>
                </span>
                <span className="dtb-product-search__price">{formatPrice(product)}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
