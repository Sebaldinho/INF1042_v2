"""Interface des menus : boutons cliquables à la souris (ou choisis au clavier)."""

import pygame

from settings import ACCENT_COLOR, TEXT_COLOR


class Button:
    """Bouton rectangulaire avec un texte, qui s'éclaire quand la souris le survole."""

    def __init__(
        self,
        text: str,
        center: tuple[int, int],
        size: tuple[int, int] = (280, 54),
        color: tuple = (46, 40, 70),
        subtitle: str = "",
    ) -> None:
        self.text = text
        self.subtitle = subtitle
        self.rect = pygame.Rect((0, 0), size)
        self.rect.center = center
        self.color = color
        self.selected = False  # vrai quand la souris le survole ou qu'il est choisi au clavier

    def contains(self, position: tuple[int, int]) -> bool:
        return self.rect.collidepoint(position)

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, small_font: pygame.font.Font) -> None:
        rect = self.rect.move(0, -2) if self.selected else self.rect
        # Ombre, fond, bordure
        pygame.draw.rect(surface, (0, 0, 0), rect.move(0, 5), border_radius=10)
        fill = [min(255, c + 30) for c in self.color] if self.selected else self.color
        pygame.draw.rect(surface, fill, rect, border_radius=10)
        border = ACCENT_COLOR if self.selected else (120, 110, 150)
        pygame.draw.rect(surface, border, rect, 3, border_radius=10)
        # Petit shuriken devant le bouton choisi
        if self.selected:
            x, y = rect.left - 22, rect.centery
            pygame.draw.polygon(surface, ACCENT_COLOR, [(x, y - 9), (x + 3, y - 3), (x + 9, y), (x + 3, y + 3),
                                                        (x, y + 9), (x - 3, y + 3), (x - 9, y), (x - 3, y - 3)])

        if self.subtitle:
            label = font.render(self.text, True, TEXT_COLOR)
            surface.blit(label, label.get_rect(center=(rect.centerx, rect.centery - 11)))
            sub = small_font.render(self.subtitle, True, (200, 200, 220))
            surface.blit(sub, sub.get_rect(center=(rect.centerx, rect.centery + 14)))
        else:
            label = font.render(self.text, True, TEXT_COLOR)
            surface.blit(label, label.get_rect(center=rect.center))


class Menu:
    """Liste verticale de boutons : la souris ou les flèches / W-S choisissent, clic ou Entrée valide.

    `handle_event` renvoie l'identifiant du bouton activé, ou None.
    """

    def __init__(self, buttons: list[tuple[str, Button]]) -> None:
        self.ids = [button_id for button_id, _ in buttons]
        self.buttons = [button for _, button in buttons]
        self.index = 0
        self._refresh()

    def _refresh(self) -> None:
        for i, button in enumerate(self.buttons):
            button.selected = i == self.index

    def button(self, button_id: str) -> Button:
        return self.buttons[self.ids.index(button_id)]

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.MOUSEMOTION:
            for i, button in enumerate(self.buttons):
                if button.contains(event.pos):
                    self.index = i
                    self._refresh()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, button in enumerate(self.buttons):
                if button.contains(event.pos):
                    self.index = i
                    self._refresh()
                    return self.ids[i]
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
                self.index = (self.index + 1) % len(self.buttons)
                self._refresh()
            elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
                self.index = (self.index - 1) % len(self.buttons)
                self._refresh()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.ids[self.index]
        return None

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, small_font: pygame.font.Font) -> None:
        for button in self.buttons:
            button.draw(surface, font, small_font)
