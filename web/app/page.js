import Link from "next/link"
import CardGrid from "./_components/CardGrid"

import { getCards } from "@/lib/cards"

export default function Home (){
  return(
    <main className="mx-auto max-w-7xl p-8">
      <h1 className="text-4xl font-bold tracking-tight">Reality Fracture</h1>
      <p className="mt-1 mb-8 text-muted">295 cards - 17Lands Premier Draft data </p>
      <Link href="/replay" className="text-sm text-accent hover:underline">Replay a draft →</Link>
      <CardGrid cards={getCards()} /> 
    </main>
  )
}