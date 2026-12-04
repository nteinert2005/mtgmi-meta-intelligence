import cards from "@/data/cards/FRA.json"
import { slugify } from "./slug"

export function getCards(){
    return cards 
}

export function getCard(slug){
    return cards.find((card) => slugify(card.name) === slug);
}

export function getCardByName(name) {
    return cards.find((card) => card.name === name)
}