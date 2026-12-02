from classes import Hub
import pygame
from dataclasses import dataclass


def draw_stuff(history: list[str], turn: int, screen: tuple[int, int]) -> None:
    state = history[turn]
    screen.blit()
