const DAY_MS = 86_400_000;

/** @typedef {Date | string | number} DateInput */

/** @param {DateInput} value @returns {number | null} */
function utcDay(value) {
  const date = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(date.getTime())) return null;
  return Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate());
}

/**
 * Return elapsed nights between departure and return dates.
 * Invalid or reversed ranges return null; same-day trips return zero.
 * @param {DateInput} startDate
 * @param {DateInput} endDate
 * @returns {number | null}
 */
export function calculateNights(startDate, endDate) {
  const start = utcDay(startDate);
  const end = utcDay(endDate);
  if (start === null || end === null || end < start) return null;
  return (end - start) / DAY_MS;
}

/** @param {DateInput} startDate @param {DateInput} endDate @returns {string} */
export function formatTripDuration(startDate, endDate) {
  const nights = calculateNights(startDate, endDate);
  if (nights === null) return "راجع تاريخي السفر والعودة";
  if (nights === 0) return "رحلة يوم واحد";
  if (nights === 1) return "ليلة واحدة";
  if (nights === 2) return "ليلتان";
  if (nights <= 10) return `${nights} ليالٍ`;
  return `${nights} ليلة`;
}
