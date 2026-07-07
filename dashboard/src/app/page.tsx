"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

// static export can't serve HTTP redirects — hop to /admin on the client
export default function Home() {
  const router = useRouter();
  useEffect(() => router.replace("/admin"), [router]);
  return null;
}
