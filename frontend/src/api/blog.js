import { apiClient } from './client.js';

const ENDPOINT = '/wp-json/wp/v2/posts';
const EMBED = 'author,wp:featuredmedia,wp:term';

function decodeHtml(value = '') {
  if (typeof document === 'undefined') return String(value || '').replace(/<[^>]*>/g, '').trim();
  const parsed = new DOMParser().parseFromString(String(value || ''), 'text/html');
  return parsed.body.textContent || '';
}

function safeImageUrl(value) {
  if (typeof value !== 'string' || !value) return '';
  try {
    const url = new URL(value, window.location.origin);
    return ['https:', 'http:'].includes(url.protocol) ? url.href : '';
  } catch {
    return '';
  }
}

function normalizePost(item) {
  if (!item || !Number.isInteger(Number(item.id)) || !/^[a-z0-9-]+$/.test(item.slug || '')) return null;
  const title = decodeHtml(item.title?.rendered);
  if (!title) return null;
  const media = item._embedded?.['wp:featuredmedia']?.[0] || null;
  const sizes = Object.values(media?.media_details?.sizes || {})
    .filter((size) => {
      if (!size || typeof size.source_url !== 'string' || Number(size.width) <= 0 || Number(size.height) <= 0) return false;
      const sizeRatio = Number(size.width) / Number(size.height);
      return sizeRatio >= 1.45 && sizeRatio <= 2.2;
    })
    .sort((a, b) => Number(a.width) - Number(b.width));
  const cardSource = sizes.find((size) => Number(size.width) >= 600)?.source_url || sizes[sizes.length - 1]?.source_url || '';
  const source = safeImageUrl(media?.source_url);
  const width = Number(media?.media_details?.width) || 0;
  const height = Number(media?.media_details?.height) || 0;
  const ratio = height > 0 ? width / height : 0;
  const alt = typeof media?.alt_text === 'string' ? decodeHtml(media.alt_text) : '';
  const validImage = Boolean(source && alt && width >= 1200 && height >= 675 && ratio >= 1.45 && ratio <= 2.2);
  const srcSet = sizes.map((size) => `${safeImageUrl(size.source_url)} ${Number(size.width)}w`).filter((entry) => !entry.startsWith(' w')).join(', ');
  const excerpt = decodeHtml(item.excerpt?.rendered);
  const contentHtml = typeof item.content?.rendered === 'string' ? item.content.rendered : '';
  const words = decodeHtml(contentHtml).split(/\s+/).filter(Boolean).length;
  const meta = item.meta && typeof item.meta === 'object' ? item.meta : {};
  const categories = (item._embedded?.['wp:term'] || []).flat().filter((term) => term?.taxonomy === 'category');
  return {
    id: Number(item.id), slug: item.slug, title, excerpt, contentHtml,
    date: typeof item.date === 'string' ? item.date : '',
    modified: typeof item.modified === 'string' ? item.modified : '',
    authorName: typeof item._embedded?.author?.[0]?.name === 'string' ? decodeHtml(item._embedded.author[0].name) : '',
    seoTitle: typeof meta._dtb_blog_seo_title === 'string' ? decodeHtml(meta._dtb_blog_seo_title) : '',
    seoDescription: typeof meta._dtb_blog_seo_description === 'string' ? decodeHtml(meta._dtb_blog_seo_description) : '',
    noindex: Boolean(meta._dtb_blog_noindex),
    categories: categories.filter((term) => typeof term.slug === 'string').map((term) => ({ id: Number(term.id), slug: term.slug, name: decodeHtml(term.name) })),
    image: validImage ? { src: source, cardSrc: safeImageUrl(cardSource) || source, srcSet: srcSet || undefined, alt, width, height } : null,
    readMinutes: Math.max(1, Math.ceil(words / 220)),
  };
}

function queryUrl({ page = 1, perPage = 24, search = '', slug = '' } = {}) {
  const params = new URLSearchParams({
    page: String(Math.max(1, Math.min(1000, Number(page) || 1))),
    per_page: String(Math.max(1, Math.min(100, Number(perPage) || 24))),
    _embed: EMBED,
    _fields: 'id,slug,date,modified,title,excerpt,content,author,meta,_links,_embedded',
    dtb_blog: 'true',
    dtb_indexable: 'true',
  });
  if (search) params.set('search', String(search).slice(0, 120));
  if (slug && /^[a-z0-9-]+$/.test(slug)) params.set('slug[]', slug);
  return `${ENDPOINT}?${params.toString()}`;
}

export async function getBlogPosts(options = {}) {
  const data = await apiClient(queryUrl(options), { globalLoading: false, signal: options.signal });
  if (!Array.isArray(data)) throw new Error('The blog response was not a list.');
  return data.map(normalizePost).filter(Boolean);
}

export async function getBlogPostBySlug(slug, { signal } = {}) {
  if (typeof slug !== 'string' || !/^[a-z0-9-]+$/.test(slug)) return null;
  const params = new URLSearchParams(queryUrl({ slug, perPage: 1 }).split('?')[1]);
  params.delete('dtb_indexable');
  const data = await apiClient(`${ENDPOINT}?${params.toString()}`, { globalLoading: false, signal });
  if (!Array.isArray(data) || !data.length) return null;
  const post = normalizePost(data[0]);
  if (!post) throw new Error('The blog article response is incomplete.');
  return post;
}

export function formatBlogDate(value) {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('en-US', { year: 'numeric', month: 'long', day: 'numeric' }).format(date);
}
