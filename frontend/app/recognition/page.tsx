import { redirect } from "next/navigation";

/** Beranda kini adalah recognition; path lama diarahkan ke sana. */
export default function RecognitionPage() {
  redirect("/");
}
