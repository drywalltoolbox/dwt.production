import { OFFICIAL_REPAIR_CATALOG } from './repairCatalogOfficial.generated.js';
import { getRepairToolFamilyFromCategory } from './repairPackages.js';

const brands = OFFICIAL_REPAIR_CATALOG?.brands || {};

export function hasOfficialRepairModel(brand = '', sku = '') {
  const brandName = Object.keys(brands).find((name) => name.toLocaleLowerCase() === String(brand).trim().toLocaleLowerCase());
  const modelSku = String(sku).trim();
  if (!brandName || !modelSku) return false;
  return Object.values(brands[brandName]?.modelsByCategory || {})
    .some((models) => models.some((model) => String(model?.sku || '') === modelSku));
}

export function getOfficialRepairBrands() {
  return Object.keys(brands).sort((a, b) => a.localeCompare(b));
}

export function resolveOfficialRepairBrand(value = '') {
  const requested = String(value || '').trim().toLocaleLowerCase();
  if (!requested) return '';
  return getOfficialRepairBrands().find((brand) => brand.toLocaleLowerCase() === requested) || '';
}

export function resolveOfficialRepairSelection(brandValue = '', skuValue = '') {
  const toolBrand = resolveOfficialRepairBrand(brandValue);
  const sku = String(skuValue || '').trim();
  const matches = toolBrand && sku
    ? Object.entries(brands[toolBrand]?.modelsByCategory || {})
      .filter(([, models]) => models.some((model) => String(model?.sku || '') === sku))
    : [];
  return {
    toolBrand,
    toolCategory: matches.length === 1 ? matches[0][0] : '',
    toolModel: matches.length === 1 ? sku : '',
  };
}

export function getOfficialRepairCategoriesForBrand(brand = '') {
  return Object.keys(brands[brand]?.modelsByCategory || {}).sort((a, b) => a.localeCompare(b));
}

export function getOfficialRepairCategoriesForFamily(brand = '', family = '') {
  const categories = getOfficialRepairCategoriesForBrand(brand);
  if (!family) return categories;
  return categories.filter((category) => getRepairToolFamilyFromCategory(category) === family);
}

export function getOfficialRepairModelsForBrandCategory(brand = '', category = '') {
  return (brands[brand]?.modelsByCategory?.[category] || [])
    .filter((model) => model?.sku)
    .map((model) => ({ value: model.sku, label: `${model.name} — ${model.sku}` }))
    .sort((a, b) => a.label.localeCompare(b.label));
}

export function getOfficialRepairModelLabel(brand = '', category = '', sku = '') {
  const model = brands[brand]?.modelsByCategory?.[category]?.find((entry) => entry.sku === sku);
  return model ? `${model.name} — ${model.sku}` : sku;
}
