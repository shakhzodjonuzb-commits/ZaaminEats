export function formatUZS(amount: number): string {
  return `${Math.round(amount).toLocaleString("uz-UZ").replace(/,/g, " ")} so'm`;
}

export function formatTimeShort(iso: string): string {
  try {
    return new Date(iso).toLocaleTimeString("uz-UZ", { hour: "2-digit", minute: "2-digit" });
  } catch {
    return "";
  }
}

export const ORDER_STEPS = [
  { key: "RESTAURANT_PENDING", label: "Restoran kutmoqda" },
  { key: "ACCEPTED", label: "Qabul qilindi" },
  { key: "PREPARING", label: "Tayyorlanmoqda" },
  { key: "READY_FOR_PICKUP", label: "Tayyor" },
  { key: "COURIER_ASSIGNED", label: "Kuryer biriktirildi" },
  { key: "PICKED_UP", label: "Kuryer oldi" },
  { key: "ON_THE_WAY", label: "Yo'lda" },
  { key: "DELIVERED", label: "Yetkazildi" },
] as const;

export const STATE_LABELS_UZ: Record<string, string> = {
  CREATED: "Yaratildi",
  RESTAURANT_PENDING: "Restoran tasdig'ini kutmoqda",
  ACCEPTED: "Restoran qabul qildi",
  PREPARING: "Tayyorlanmoqda",
  READY_FOR_PICKUP: "Olib ketishga tayyor",
  WAITING_FOR_COURIER: "Kuryer qidirilmoqda",
  COURIER_ASSIGNED: "Kuryer biriktirildi",
  PICKED_UP: "Kuryer oldi",
  ON_THE_WAY: "Yo'lda",
  DELIVERED: "Yetkazib berildi",
  REJECTED: "Restoran rad etdi",
  CANCELLED: "Bekor qilindi",
  DELIVERY_ISSUE: "Yetkazish muammosi",
};
