import { Suspense } from "react";

import { LoginForm } from "@/components/LoginForm";

/** Halaman login admin (keputusan O2/D32) — publik, dilindungi kredensial. */
export default function LoginPage() {
  // Suspense: LoginForm membaca useSearchParams (butuh boundary di Next 14).
  return (
    <Suspense>
      <LoginForm />
    </Suspense>
  );
}
