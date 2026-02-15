import pygame
import sys
import random
import os
from pygame.locals import *

# Initialize pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Thai Cooking Challenge")

# Load dish images
DISH_IMAGES = {}
try:
    DISH_IMAGES = {
        "Pad Thai": pygame.image.load(os.path.join("images", "pad_thai.jpg")),
        "Tom Yum Soup": pygame.image.load(os.path.join("images", "tom_yum.jpg")),
        "Green Curry": pygame.image.load(os.path.join("images", "green_curry.jpg")),
        "Som Tum (Papaya Salad)": pygame.image.load(os.path.join("images", "som_tum.jpg")),
        "Massaman Curry": pygame.image.load(os.path.join("images", "massaman_curry.jpg"))
    }
    print("Successfully loaded all dish images")
except Exception as e:
    print(f"Error loading images: {e}")
    
# Load background images
try:
    MENU_BACKGROUND = pygame.image.load(os.path.join("images", "menu_background.jpg"))
    GAME_BACKGROUND = pygame.image.load(os.path.join("images", "game_background.jpg"))
    print("Successfully loaded background images")
except Exception as e:
    print(f"Error loading background images: {e}")
    MENU_BACKGROUND = None
    GAME_BACKGROUND = None

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# Fonts - Adjusted for better text fitting
TITLE_FONT = pygame.font.SysFont("Arial", 36, bold=True)
NORMAL_FONT = pygame.font.SysFont("Arial", 20)
BUTTON_FONT = pygame.font.SysFont("Arial", 16)
SMALL_FONT = pygame.font.SysFont("Arial", 14)

# Game variables
clock = pygame.time.Clock()
FPS = 60

# Thai dishes and their correct ingredients
THAI_DISHES = {
    "Pad Thai": ["Rice Noodles", "Tofu", "Bean Sprouts", "Peanuts", "Lime", "Egg"],
    "Tom Yum Soup": ["Lemongrass", "Galangal", "Kaffir Lime Leaves", "Shrimp", "Mushrooms", "Chili"],
    "Green Curry": ["Green Curry Paste", "Coconut Milk", "Thai Eggplant", "Bamboo Shoots", "Thai Basil", "Chicken"],
    "Som Tum (Papaya Salad)": ["Green Papaya", "Tomatoes", "Peanuts", "Lime", "Fish Sauce", "Chili"],
    "Massaman Curry": ["Massaman Curry Paste", "Coconut Milk", "Potatoes", "Peanuts", "Onions", "Beef"]
}

# All possible ingredients (correct + distractors)
ALL_INGREDIENTS = [
    "Rice Noodles", "Tofu", "Bean Sprouts", "Peanuts", "Lime", "Egg",
    "Lemongrass", "Galangal", "Kaffir Lime Leaves", "Shrimp", "Mushrooms", "Chili",
    "Green Curry Paste", "Coconut Milk", "Thai Eggplant", "Bamboo Shoots", "Thai Basil", "Chicken",
    "Green Papaya", "Tomatoes", "Fish Sauce",
    "Massaman Curry Paste", "Potatoes", "Onions", "Beef",
    "Carrots", "Broccoli", "Cheese", "Soy Sauce", "Ginger", "Garlic", "Cinnamon", "Cumin",
    "Pasta", "Tomato Sauce", "Olive Oil", "Basil", "Oregano", "Parsley"
]

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        self.is_selected = False
        
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        if self.is_selected:
            color = GREEN
            
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=5)
        
        # Use smaller font for longer text
        if len(self.text) > 15:
            text_surface = SMALL_FONT.render(self.text, True, BLACK)
        else:
            text_surface = BUTTON_FONT.render(self.text, True, BLACK)
            
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def check_hover(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered
        
    def check_click(self):
        self.is_selected = not self.is_selected
        return self.is_selected

class Game:
    def __init__(self):
        self.state = "menu"
        self.current_dish = ""
        self.available_ingredients = []
        self.correct_ingredients = []
        self.selected_ingredients = []
        self.ingredient_buttons = []
        self.start_time = 0
        self.time_left = 60  # 60 seconds
        self.score = 0
        self.feedback = ""
        
        # Create menu buttons
        self.start_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2, 200, 50, "Start Game", YELLOW, ORANGE)
        self.quit_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 70, 200, 50, "Quit", YELLOW, ORANGE)
        
        # Create game control buttons
        self.submit_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT - 70, 200, 50, "Submit", YELLOW, ORANGE)
        self.menu_button = Button(SCREEN_WIDTH - 120, 20, 100, 40, "Menu", YELLOW, ORANGE)
        
    def start_new_round(self):
        # Select a random dish
        self.current_dish = random.choice(list(THAI_DISHES.keys()))
        self.correct_ingredients = THAI_DISHES[self.current_dish]
        
        # Create a list of available ingredients (correct + some random ones)
        self.available_ingredients = self.correct_ingredients.copy()
        
        # Add some random incorrect ingredients
        incorrect_ingredients = [i for i in ALL_INGREDIENTS if i not in self.correct_ingredients]
        random_incorrect = random.sample(incorrect_ingredients, min(10, len(incorrect_ingredients)))
        self.available_ingredients.extend(random_incorrect)
        
        # Shuffle the ingredients
        random.shuffle(self.available_ingredients)
        
        # Create ingredient buttons - adjusted for better spacing
        self.ingredient_buttons = []
        button_width = 160
        button_height = 35
        buttons_per_row = 4
        margin_x = (SCREEN_WIDTH - (buttons_per_row * button_width)) // (buttons_per_row + 1)
        margin_y = 15
        
        for i, ingredient in enumerate(self.available_ingredients):
            row = i // buttons_per_row
            col = i % buttons_per_row
            x = margin_x + col * (button_width + margin_x)
            y = 250 + row * (button_height + margin_y)  # Adjusted y position to make room for image
            
            self.ingredient_buttons.append(Button(x, y, button_width, button_height, ingredient, WHITE, YELLOW))
        
        self.selected_ingredients = []
        self.start_time = pygame.time.get_ticks()
        self.time_left = 60
        self.feedback = ""
        
    def evaluate_selection(self):
        correct_count = 0
        incorrect_count = 0
        
        for ingredient in self.selected_ingredients:
            if ingredient in self.correct_ingredients:
                correct_count += 1
            else:
                incorrect_count += 1
                
        missing_count = len(self.correct_ingredients) - correct_count
        
        # Calculate score (max 100)
        max_score = len(self.correct_ingredients) * 10
        penalty = (incorrect_count + missing_count) * 5
        round_score = max(0, max_score - penalty)
        self.score += round_score
        
        # Generate feedback
        if correct_count == len(self.correct_ingredients) and incorrect_count == 0:
            self.feedback = f"Perfect! You selected all the correct ingredients! Score: {round_score}/100"
        elif correct_count > 0 and incorrect_count == 0:
            self.feedback = f"Good try! You found {correct_count} correct ingredients but missed {missing_count}. Score: {round_score}/100"
        elif correct_count == 0:
            self.feedback = f"Oops! You didn't select any correct ingredients. Score: {round_score}/100"
        else:
            self.feedback = f"Mixed results: {correct_count} correct, {incorrect_count} incorrect, {missing_count} missing. Score: {round_score}/100"
            
        # Show the correct ingredients - split into multiple lines if needed
        correct_ingredients_text = "Correct ingredients: "
        ingredients_per_line = 3
        for i, ingredient in enumerate(self.correct_ingredients):
            if i > 0 and i % ingredients_per_line == 0:
                correct_ingredients_text += "\n"
            correct_ingredients_text += ingredient
            if i < len(self.correct_ingredients) - 1 and (i + 1) % ingredients_per_line != 0:
                correct_ingredients_text += ", "
                
        self.feedback += "\n" + correct_ingredients_text
        
    def draw_menu(self):
        # Draw background
        if MENU_BACKGROUND:
            SCREEN.blit(MENU_BACKGROUND, (0, 0))
        else:
            SCREEN.fill(WHITE)
        
        # Draw title with shadow effect
        title_shadow = TITLE_FONT.render("Thai Cooking Challenge", True, (50, 50, 50))
        title = TITLE_FONT.render("Thai Cooking Challenge", True, (255, 220, 100))
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 80))
        SCREEN.blit(title_shadow, (title_rect.x + 2, title_rect.y + 2))
        SCREEN.blit(title, title_rect)
        
        # Draw subtitle
        subtitle_text = "Pick the correct ingredients for Thai dishes in 60 seconds!"
        subtitle = NORMAL_FONT.render(subtitle_text, True, BLACK)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, 130))
        SCREEN.blit(subtitle, subtitle_rect)
        
        # Draw a collage of dish images
        image_size = 120
        positions = [
            (SCREEN_WIDTH//2 - image_size - 10, 200),
            (SCREEN_WIDTH//2 + 10, 200),
            (SCREEN_WIDTH//2 - image_size - 10, 200 + image_size + 10),
            (SCREEN_WIDTH//2 + 10, 200 + image_size + 10),
            (SCREEN_WIDTH//2 - image_size//2, 200 + image_size//2)
        ]
        
        for i, (dish_name, image) in enumerate(DISH_IMAGES.items()):
            if i >= len(positions):
                break
                
            # Scale image
            scaled_image = pygame.transform.scale(image, (image_size, image_size))
            
            # Add a border to the image
            pygame.draw.rect(SCREEN, (255, 220, 100), 
                            (positions[i][0]-3, positions[i][1]-3, image_size+6, image_size+6), 3)
            
            SCREEN.blit(scaled_image, positions[i])
        
        # Draw buttons with shadow effect
        self.start_button.draw(SCREEN)
        self.quit_button.draw(SCREEN)
        
    def draw_game(self):
        # Draw background
        if GAME_BACKGROUND:
            SCREEN.blit(GAME_BACKGROUND, (0, 0))
        else:
            SCREEN.fill(WHITE)
        
        # Draw dish name with shadow effect
        dish_text_shadow = TITLE_FONT.render(f"Cook: {self.current_dish}", True, (50, 50, 50))
        dish_text = TITLE_FONT.render(f"Cook: {self.current_dish}", True, (200, 50, 50))
        dish_rect = dish_text.get_rect(center=(SCREEN_WIDTH//2, 50))
        SCREEN.blit(dish_text_shadow, (dish_rect.x + 2, dish_rect.y + 2))
        SCREEN.blit(dish_text, dish_rect)
        
        # Draw dish image with decorative frame
        dish_image = DISH_IMAGES[self.current_dish]
        # Scale image if needed
        dish_image = pygame.transform.scale(dish_image, (200, 120))
        image_rect = dish_image.get_rect(center=(SCREEN_WIDTH//2, 120))
        
        # Draw decorative frame around the image
        pygame.draw.rect(SCREEN, (200, 150, 50), 
                        (image_rect.x - 5, image_rect.y - 5, image_rect.width + 10, image_rect.height + 10), 5)
        
        SCREEN.blit(dish_image, image_rect)
        
        # Draw instructions
        instructions = NORMAL_FONT.render("Select the correct ingredients and click Submit", True, BLACK)
        instructions_rect = instructions.get_rect(center=(SCREEN_WIDTH//2, 200))
        SCREEN.blit(instructions, instructions_rect)
        
        # Draw timer with color change based on time left
        elapsed_time = (pygame.time.get_ticks() - self.start_time) // 1000
        self.time_left = max(0, 60 - elapsed_time)
        
        timer_color = GREEN if self.time_left > 20 else YELLOW if self.time_left > 10 else RED
        timer_text = NORMAL_FONT.render(f"Time: {self.time_left}s", True, timer_color)
        
        # Add timer background
        timer_rect = pygame.Rect(15, 15, 100, 30)
        pygame.draw.rect(SCREEN, (240, 240, 240), timer_rect)
        pygame.draw.rect(SCREEN, timer_color, timer_rect, 2)
        SCREEN.blit(timer_text, (20, 20))
        
        # Draw score with background
        score_rect = pygame.Rect(15, 50, 100, 30)
        pygame.draw.rect(SCREEN, (240, 240, 240), score_rect)
        pygame.draw.rect(SCREEN, BLUE, score_rect, 2)
        score_text = NORMAL_FONT.render(f"Score: {self.score}", True, BLUE)
        SCREEN.blit(score_text, (20, 50))
        
        # Draw ingredient buttons
        for button in self.ingredient_buttons:
            button.draw(SCREEN)
            
        # Draw control buttons
        self.submit_button.draw(SCREEN)
        self.menu_button.draw(SCREEN)
        
    def draw_results(self):
        # Draw background
        if GAME_BACKGROUND:
            SCREEN.blit(GAME_BACKGROUND, (0, 0))
        else:
            SCREEN.fill(WHITE)
        
        # Draw dish name with shadow effect
        dish_text_shadow = TITLE_FONT.render(f"{self.current_dish}", True, (50, 50, 50))
        dish_text = TITLE_FONT.render(f"{self.current_dish}", True, (200, 50, 50))
        dish_rect = dish_text.get_rect(center=(SCREEN_WIDTH//2, 50))
        SCREEN.blit(dish_text_shadow, (dish_rect.x + 2, dish_rect.y + 2))
        SCREEN.blit(dish_text, dish_rect)
        
        # Draw dish image with decorative frame
        dish_image = DISH_IMAGES[self.current_dish]
        # Scale image if needed
        dish_image = pygame.transform.scale(dish_image, (200, 120))
        image_rect = dish_image.get_rect(center=(SCREEN_WIDTH//2, 100))
        
        # Draw decorative frame around the image
        pygame.draw.rect(SCREEN, (200, 150, 50), 
                        (image_rect.x - 5, image_rect.y - 5, image_rect.width + 10, image_rect.height + 10), 5)
        
        SCREEN.blit(dish_image, image_rect)
        
        # Draw feedback panel
        feedback_panel = pygame.Rect(SCREEN_WIDTH//2 - 300, 180, 600, 200)
        pygame.draw.rect(SCREEN, (240, 240, 240), feedback_panel)
        pygame.draw.rect(SCREEN, (100, 100, 100), feedback_panel, 2)
        
        # Draw feedback - handle multiline text better
        y_pos = 190
        for line in self.feedback.split('\n'):
            # For long lines, we might need to split them further
            if len(line) > 60:
                words = line.split()
                current_line = ""
                for word in words:
                    test_line = current_line + " " + word if current_line else word
                    if len(test_line) < 60:
                        current_line = test_line
                    else:
                        feedback_text = NORMAL_FONT.render(current_line, True, BLACK)
                        feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
                        SCREEN.blit(feedback_text, feedback_rect)
                        y_pos += 30
                        current_line = word
                
                if current_line:
                    feedback_text = NORMAL_FONT.render(current_line, True, BLACK)
                    feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
                    SCREEN.blit(feedback_text, feedback_rect)
                    y_pos += 30
            else:
                feedback_text = NORMAL_FONT.render(line, True, BLACK)
                feedback_rect = feedback_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
                SCREEN.blit(feedback_text, feedback_rect)
                y_pos += 30
            
        # Draw score
        score_text = TITLE_FONT.render(f"Total Score: {self.score}", True, BLUE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, y_pos + 30))
        SCREEN.blit(score_text, score_rect)
        
        # Draw continue button with shadow effect
        continue_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT - 100, 200, 50, "Continue", YELLOW, ORANGE)
        
        # Draw shadow first
        shadow_rect = pygame.Rect(continue_button.rect.x + 3, continue_button.rect.y + 3, 
                                continue_button.rect.width, continue_button.rect.height)
        pygame.draw.rect(SCREEN, (100, 100, 100), shadow_rect, border_radius=5)
        
        continue_button.draw(SCREEN)
        
        return continue_button
        
    def run(self):
        running = True
        
        while running:
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                    
                if event.type == MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        if self.state == "menu":
                            if self.start_button.check_hover(mouse_pos):
                                self.state = "game"
                                self.start_new_round()
                            elif self.quit_button.check_hover(mouse_pos):
                                running = False
                                
                        elif self.state == "game":
                            if self.menu_button.check_hover(mouse_pos):
                                self.state = "menu"
                            elif self.submit_button.check_hover(mouse_pos):
                                self.evaluate_selection()
                                self.state = "results"
                            else:
                                for button in self.ingredient_buttons:
                                    if button.check_hover(mouse_pos):
                                        button.check_click()
                                        if button.is_selected:
                                            self.selected_ingredients.append(button.text)
                                        else:
                                            self.selected_ingredients.remove(button.text)
                                            
                        elif self.state == "results":
                            continue_button = self.draw_results()
                            if continue_button.check_hover(mouse_pos):
                                self.state = "game"
                                self.start_new_round()
            
            # Update button hover states
            if self.state == "menu":
                self.start_button.check_hover(mouse_pos)
                self.quit_button.check_hover(mouse_pos)
            elif self.state == "game":
                self.submit_button.check_hover(mouse_pos)
                self.menu_button.check_hover(mouse_pos)
                for button in self.ingredient_buttons:
                    button.check_hover(mouse_pos)
                    
                # Check if time is up
                if self.time_left <= 0:
                    self.evaluate_selection()
                    self.state = "results"
            
            # Draw the current state
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "game":
                self.draw_game()
            elif self.state == "results":
                self.draw_results()
                
            pygame.display.update()
            clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
