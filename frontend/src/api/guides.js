import { apiClient } from './client.js';

const ENDPOINT = '/wp-json/wp/v2/guides';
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

function normalizeGuide(item) {
  if (!item || !Number.isInteger(Number(item.id)) || !/^[a-z0-9-]+$/.test(item.slug || '')) return null;
  const title = decodeHtml(item.title?.rendered);
  if (!title) return null;

  const media = item._embedded?.['wp:featuredmedia']?.[0] || null;
  const sizes = Object.values(media?.media_details?.sizes || {})
    .filter((size) => size && typeof size.source_url === 'string' && Number(size.width) > 0)
    .sort((a, b) => Number(a.width) - Number(b.width));
  const source = safeImageUrl(media?.source_url);
  const imageWidth = Number(media?.media_details?.width) || 0;
  const imageHeight = Number(media?.media_details?.height) || 0;
  const imageRatio = imageHeight > 0 ? imageWidth / imageHeight : 0;
  const imageAlt = typeof media?.alt_text === 'string' ? decodeHtml(media.alt_text) : '';
  if (!source || !imageAlt || imageWidth < 1200 || imageHeight < 675 || imageRatio < 1.45 || imageRatio > 2.2) return null;
  const srcSet = sizes.map((size) => `${safeImageUrl(size.source_url)} ${Number(size.width)}w`).filter((entry) => !entry.startsWith(' w')).join(', ');
  const terms = (item._embedded?.['wp:term'] || []).flat().filter((term) => term?.taxonomy === 'dtb_guide_topic');
  const excerpt = decodeHtml(item.excerpt?.rendered);
  const contentText = decodeHtml(item.content?.rendered);
  const words = contentText.split(/\s+/).filter(Boolean).length;
  const meta = item.meta && typeof item.meta === 'object' ? item.meta : {};

  return {
    id: Number(item.id),
    slug: item.slug,
    title,
    excerpt,
    contentHtml: typeof item.content?.rendered === 'string' ? item.content.rendered : '',
    date: typeof item.date === 'string' ? item.date : '',
    modified: typeof item.modified === 'string' ? item.modified : '',
    author: Number.isInteger(Number(item.author)) ? Number(item.author) : 0,
    authorName: typeof item._embedded?.author?.[0]?.name === 'string' ? decodeHtml(item._embedded.author[0].name) : '',
    seoTitle: typeof meta._dtb_guide_seo_title === 'string' ? decodeHtml(meta._dtb_guide_seo_title) : '',
    seoDescription: typeof meta._dtb_guide_seo_description === 'string' ? decodeHtml(meta._dtb_guide_seo_description) : '',
    noindex: Boolean(meta._dtb_guide_noindex),
    relatedSlugs: Array.isArray(meta._dtb_guide_related_slugs) ? meta._dtb_guide_related_slugs.filter((slug) => /^[a-z0-9-]+$/.test(slug)) : [],
    topics: terms.filter((term) => typeof term.slug === 'string').map((term) => ({ id: Number(term.id), slug: term.slug, name: decodeHtml(term.name) })),
    image: {
      src: source,
      srcSet: srcSet || undefined,
      alt: imageAlt,
      width: imageWidth,
      height: imageHeight,
    },
    readMinutes: Math.max(1, Math.ceil(words / 220)),
  };
}

function queryUrl({ page = 1, perPage = 24, search = '', topic = '', indexable = false, slug = '' } = {}) {
  const params = new URLSearchParams({
    page: String(Math.max(1, Math.min(1000, Number(page) || 1))),
    per_page: String(Math.max(1, Math.min(100, Number(perPage) || 24))),
    _embed: EMBED,
    _fields: 'id,slug,date,modified,title,excerpt,content,author,meta,_links,_embedded',
  });
  if (search) params.set('search', String(search).slice(0, 120));
  if (topic && /^[a-z0-9-]+$/.test(topic)) params.set('dtb_topic', topic);
  if (indexable) params.set('dtb_indexable', 'true');
  if (slug && /^[a-z0-9-]+$/.test(slug)) params.set('slug', slug);
  return `${ENDPOINT}?${params.toString()}`;
}

export async function getGuides(options = {}) {
  const data = await apiClient(queryUrl({ ...options, indexable: true }), { globalLoading: false, signal: options.signal });
  if (!Array.isArray(data)) throw new Error('The guides response was not a list.');
  return data.map(normalizeGuide).filter(Boolean);
}

export async function getGuideBySlug(slug, { signal } = {}) {
  if (typeof slug !== 'string' || !/^[a-z0-9-]+$/.test(slug)) return null;
  const data = await apiClient(queryUrl({ slug, perPage: 1 }), { globalLoading: false, signal });
  if (!Array.isArray(data)) throw new Error('The guide response was not a list.');
  if (!data.length) return null;
  const guide = normalizeGuide(data[0]);
  if (!guide) throw new Error('The guide response is incomplete.');
  return guide;
}

export function stripGuideHtml(value = '') {
  return decodeHtml(value).replace(/\s+/g, ' ').trim();
}

export function formatGuideDate(value) {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return new Intl.DateTimeFormat('en-US', { year: 'numeric', month: 'long', day: 'numeric' }).format(date);
}
