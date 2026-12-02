from classes import Hub
import pygame
from dataclasses import dataclass


# contenitore con tutti i valori di layout calcolati una sola volta
@dataclass
class Layout:
    # fattore di conversione unità di mondo -> pixel
    scale: float
    # spostamento orizzontale in pixel
    off_x: float
    # spostamento verticale in pixel
    off_y: float
    # raggio degli hub in pixel
    hub_r: int
    # spessore delle connessioni in pixel
    line_w: int
    # font per i nomi, già dimensionato
    font: pygame.font.Font


# Ottiene le coordinate piu' in alto, in basso, a destra e a sinistra per
# rappresentare gli hub in modo proporzionato
def get_sizes(hub_list: list[Hub]) -> tuple[int, int, int, int]:
    # Prende i primi valori disponibili come valori iniziali
    max_w = hub_list[0].x
    min_w = hub_list[0].y
    max_h = hub_list[0].x
    min_h = hub_list[0].y
    # Vengono trovati i valori massimi e minimi per rappresentare gli hub
    # proporzionalmente
    for hub in hub_list:
        if hub.x > max_w:
            max_w = hub.x
        if hub.x < min_w:
            min_w = hub.x
        if hub.y > max_h:
            max_h = hub.y
        if hub.y < min_h:
            min_h = hub.y
    return (max_w, min_w, max_h, min_h)


def create_layout(screen: tuple[int, int], sizes: tuple[int, int, int, int],
                  hub_list: list[Hub]) -> Layout:
    sw = screen[0]
    sh = screen[1]
    max_w = sizes[0]
    min_w = sizes[1]
    max_h = sizes[2]
    min_h = sizes[3]
    # Le dimensioni della mappa sono da 1(in caso di max_w/h = min_w/h) o la
    # differenza tra i rispettivi valori di max e min
    map_w = max(1, max_w - min_w)
    map_h = max(1, max_h - min_h)
    # Si calcolano i margini da lasciare vuoi per evitare che gli hub vicini
    # ai bordi vengano tagliati
    margin = 0.08 * min(sw, sh)
    # Si calcola la scala per definire quanto sara' grande la rappresentazione
    # dei vari hub, droni e connessioni, prendendo il valore minimo
    scale = min((sw - 2 * margin) / map_w, (sh - 2 * margin) / map_h)
    # Si calcolano gli offset per definire quanto saranno distanti gli hub dai
    # bordi. Il valore iniziale e' diviso per 2 per fare off_x dx e sx e off_y
    # superiore e inferiore
    off_x = (sw - map_w * scale) / 2 - min_w * scale
    off_y = (sh - map_h * scale) / 2 - min_h * scale
