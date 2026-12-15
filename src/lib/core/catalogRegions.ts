import { coverageAreas } from './catalogAreas';

/** Six geographic browsing regions of Vietnam, then the neighbouring countries, mapped to the archive's pre-July-2025 provinces.
 * Source: https://en.baochinhphu.vn/six-socio-economic-development-zones-111221027163100671.htm
 * These are locators, not historical administrative units or post-merger provinces. */
export const CATALOG_REGIONS = [
  {
    key: 'northern-midlands-mountains',
    en: 'Northern Midlands & Mountains',
    vi: 'Trung du và miền núi Bắc Bộ',
    provinces: [
      'Hà Giang',
      'Cao Bằng',
      'Bắc Kạn',
      'Tuyên Quang',
      'Lào Cai',
      'Yên Bái',
      'Thái Nguyên',
      'Lạng Sơn',
      'Bắc Giang',
      'Phú Thọ',
      'Điện Biên',
      'Lai Châu',
      'Sơn La',
      'Hòa Bình',
    ],
  },
  {
    key: 'red-river-delta',
    en: 'Red River Delta',
    vi: 'Đồng bằng sông Hồng',
    provinces: [
      'Hà Nội',
      'Hải Phòng',
      'Hải Dương',
      'Hưng Yên',
      'Vĩnh Phúc',
      'Bắc Ninh',
      'Thái Bình',
      'Nam Định',
      'Hà Nam',
      'Ninh Bình',
      'Quảng Ninh',
    ],
  },
  {
    key: 'central-coast',
    en: 'North Central & Central Coast',
    vi: 'Bắc Trung Bộ và duyên hải miền Trung',
    provinces: [
      'Thanh Hóa',
      'Nghệ An',
      'Hà Tĩnh',
      'Quảng Bình',
      'Quảng Trị',
      'Thừa Thiên Huế',
      'Đà Nẵng',
      'Quảng Nam',
      'Quảng Ngãi',
      'Bình Định',
      'Phú Yên',
      'Khánh Hòa',
      'Ninh Thuận',
      'Bình Thuận',
    ],
  },
  {
    key: 'central-highlands',
    en: 'Central Highlands',
    vi: 'Tây Nguyên',
    provinces: ['Kon Tum', 'Gia Lai', 'Đắk Lắk', 'Đắk Nông', 'Lâm Đồng'],
  },
  {
    key: 'southeast',
    en: 'Southeast',
    vi: 'Đông Nam Bộ',
    provinces: [
      'Hồ Chí Minh',
      'Bình Dương',
      'Bình Phước',
      'Đồng Nai',
      'Tây Ninh',
      'Bà Rịa–Vũng Tàu',
    ],
  },
  {
    key: 'mekong-delta',
    en: 'Mekong Delta',
    vi: 'Đồng bằng sông Cửu Long',
    provinces: [
      'Cần Thơ',
      'Long An',
      'Tiền Giang',
      'Bến Tre',
      'Trà Vinh',
      'Vĩnh Long',
      'An Giang',
      'Đồng Tháp',
      'Kiên Giang',
      'Hậu Giang',
      'Sóc Trăng',
      'Bạc Liêu',
      'Cà Mau',
    ],
  },
  /* Neighbouring countries. Their provinces sit in `maps.regions` as "<province>, <country>"
     (scripts/lib/abroadProvinces.mjs, geoBoundaries ADM1), so the same filter finds them. */
  {
    key: 'laos',
    country: true,
    en: 'Laos',
    vi: 'Lào',
    provinces: [
      'Attapeu, Laos',
      'Bokeo, Laos',
      'Bolikhamsai, Laos',
      'Champasak, Laos',
      'Houaphan, Laos',
      'Khammouane, Laos',
      'Luang Namtha, Laos',
      'Luang Prabang, Laos',
      'Oudomxay, Laos',
      'Phongsaly, Laos',
      'Salavan, Laos',
      'Savannakhet, Laos',
      'Vientiane, Laos',
      'Vientiane Capital, Laos',
      'Xaignabouli, Laos',
      'Xaisomboun, Laos',
      'Xekong, Laos',
      'Xiangkhouang, Laos',
    ],
  },
  {
    key: 'cambodia',
    country: true,
    en: 'Cambodia',
    vi: 'Campuchia',
    provinces: [
      'Banteay Meanchey, Cambodia',
      'Battambang, Cambodia',
      'Kampong Cham, Cambodia',
      'Kampong Chhnang, Cambodia',
      'Kampong Speu, Cambodia',
      'Kampong Thom, Cambodia',
      'Kampot, Cambodia',
      'Kandal, Cambodia',
      'Kep, Cambodia',
      'Koh Kong, Cambodia',
      'Kratie, Cambodia',
      'Mondulkiri, Cambodia',
      'Oddar Meanchey, Cambodia',
      'Pailin, Cambodia',
      'Phnom Penh, Cambodia',
      'Preah Sihanouk, Cambodia',
      'Preah Vihear, Cambodia',
      'Prey Veng, Cambodia',
      'Pursat, Cambodia',
      'Ratanakiri, Cambodia',
      'Siem Reap, Cambodia',
      'Stung Treng, Cambodia',
      'Svay Rieng, Cambodia',
      'Takeo, Cambodia',
      'Tbong Khmum, Cambodia',
    ],
  },
  {
    key: 'china',
    country: true,
    en: 'Southern China',
    vi: 'Nam Trung Quốc',
    provinces: ['Yunnan, China', 'Guangxi, China', 'Guangdong, China', 'Hainan, China'],
  },
] as const;

export function geographicRegions(row: { regions?: unknown; region?: unknown }): string[] {
  const areas = coverageAreas(row);
  return CATALOG_REGIONS.filter((region) =>
    areas.some((area) => (region.provinces as readonly string[]).includes(area))
  ).map((region) => region.key);
}

export function matchesGeographicRegion(
  row: { regions?: unknown; region?: unknown },
  selected: readonly string[]
): boolean {
  return !selected.length || geographicRegions(row).some((key) => selected.includes(key));
}

/** A province from a neighbouring country carries its country after a comma ("Attapeu, Laos"). */
export const ABROAD_SUFFIX = /, (Laos|Cambodia|China)$/;
export const isAbroad = (area: string) => ABROAD_SUFFIX.test(area);

const COUNTRY_VI: Record<string, string> = {
  Laos: 'Lào',
  Cambodia: 'Campuchia',
  China: 'Trung Quốc',
};
/** "Attapeu, Laos" → "Attapeu, Lào" in Vietnamese; Vietnam's provinces pass through. */
export const areaLabel = (area: string, locale: string) =>
  locale === 'vi' ? area.replace(ABROAD_SUFFIX, (_, c: string) => `, ${COUNTRY_VI[c]}`) : area;
