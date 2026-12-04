import Image from "next/image";
import Link from "next/link";
import { slugify } from "@/lib/slug";
import { COLOR_DOT } from "./colors";

export default function CardTile({card}){
    return(
        <Link href={`/cards/${slugify(card.name)}`} className="block">
        <div className="rounded-panel border border-line bg-surface p-3">
            <Image unoptimized className="w-full h-auto rounded-[4.75%]" width={488} height={680} src={card.image_url} alt={card.name}></Image>
            <p className="mt-2 truncate text-sm font-medium">{card.name}</p>
            <div className="stat mt-1 flex justify-between text-sm">
                {card.gih_games < 500 
                    ? 
                        <span className="text-muted">Not enough games</span> 
                    :
                <>
                    <span>
                        {(card.gih_wr * 100).toFixed(1) + "%"}
                    </span>
                    <span>
                        #{card.adj_rank}
                    </span>
                </>
                }
            </div>
            <div className="mt-2 flex gap-1">
                    {card.colors.map((c) => (
                        <span key={c} className={`size-2.5 rounded-full ${COLOR_DOT[c]}`} />
                    ))}
                </div>
        </div> 
        </Link>
    )
}