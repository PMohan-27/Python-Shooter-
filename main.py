import pygame  # importing pygame to project
import math  # importing math to project
import random  # importing random to project

WIDTH, HEIGHT = 1500, 800  # setting screen width and height in variables

pygame.init()  # initialize pygame

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT))  # create a screen with size of WIDTH and HEIGHT


class Enemy(pygame.sprite.Sprite):  # Enemy class

    def __init__(self, pos, group, image, speed,
                 hp):  # constructor of enemy class
        super().__init__(
            group
        )  # runs the init of pygame.sprite.Sprite while passing in group as the group of the sprite.
        self.image = image  # set image of the enemy
        self.rect = self.image.get_rect(center=pos)  # set rect of the enemy
        self.pos = pos  # set initial pos of the enemy
        self.movement = pygame.Vector2(0, 1)  # set initial movement vector
        self.speed = speed  # set speed of the enemy
        self.rot = 0  # set initial rotation of enemy
        self.hp = hp  # set hitpoints to hp
        self.clean_image = image  # make clean copy of image to transform
        self.explodeTime = -1  # initialize explode time

    def move(self):  # move function
        self.pos += self.movement * self.speed  # change pos by a unit move vector * speed
        self.rect = self.image.get_rect(
            center=self.pos)  # update the collisoion rect

    def findPlayer(self, player):  # function to locate the player
        # calculate the angle from the enemy to the player.
        self.rot = math.degrees(
            math.atan2(player.rect.centery - self.rect.centery,
                       player.rect.centerx - self.rect.centerx)) - 90
        self.image = pygame.transform.rotate(
            self.clean_image, -self.rot)  # rotate by calculated angle.

        self.movement = pygame.Vector2(0, 1).rotate(
            self.rot)  # rotate the move vector to change the movement direction
        return self.rot  # return self.rot

    def explode(self):  # function to explode enemy before death
        self.image = pygame.image.load('explosion.png').convert_alpha(
        )  # changes the image to the explosion image
        self.image = pygame.transform.scale(
            self.image, (50 * 1.5, 50 * 1.5))  # scale explosion image
        self.rect = self.image.get_rect(center=self.pos)  # update rect

        if (self.explodeTime == -1):  # check if explode time has been updated
            self.explodeTime = pygame.time.get_ticks()  # update explode time


class bombEnemy(Enemy):  # a subclass of the enemy for the bomber type

    def __init__(self, pos, group):  # constructor for the bomb enemy
        self.hp = 1  # setting health of the bomber
        self.image = pygame.transform.scale(
            pygame.image.load("bombEnemy.png").convert_alpha(),
            (107 * 0.6, 83 * 0.6))  # loading and transforming the image
        self.speed = 8  # setting the speed
        self.pos = pos  # setting the position
        self.group = group  # setting the group
        super().__init__(pos, group, self.image, self.speed,
                         self.hp)  # running init for the Enemy class

    def update(self, *args, **kwargs):  # updating the bomber enemy
        if (self.explodeTime == -1):  # checking if the explode time has updated
            self.findPlayer(kwargs.get('player'))  # rotating toward the player
            self.move()  # moving toward the player
        if self.explodeTime != -1:  # checking if the enemy has exploded
            if (pygame.time.get_ticks() - self.explodeTime
                    > 300):  # if the enemy exploded more than 300 ms ago
                self.kill(
                )  # remove this instance from all groups and python will automatically delete it
                r = random.randint(
                    1, 25)  # random int to see if a powerup will be dropped
                if (r == 1 or r == 2):  # if the random number is 1 or 2
                    p = HealthPowerUp(self.pos, self.group)  # make a new health powerup
                    powerUpGroup.add(p)  # add the powerup to the group
                elif (r == 3):  # if r is 3
                    p = FireRatePowerUp(self.pos, self.group)  # make a fire rate powerup
                    powerUpGroup.add(p)  # add it to the group


class shooterEnemy(Enemy):  # class for the shooter enemy

    def __init__(self, pos, group):  # constructor for the shooter
        self.hp = 3  # set the hp
        self.image = pygame.transform.scale(
            pygame.image.load("shooterEnemy.png").convert_alpha(),
            (107 * 0.6, 83 * 0.6))  # load and scale the image
        self.speed = 2  # set the speed
        self.pos = pos  # set initial position
        self.group = group  # set group
        self.rect = self.image.get_rect(center=pos)  # set rect (to make offsets)
        self.rangeRect = pygame.Rect(
            self.pos[0] - 400, self.pos[1] - 400, 800,
            800)  # set the range rect (to check for player)
        self.rot = 0  # set initial rotation

        self.offset_1 = pygame.Vector2(-25, 40).rotate(
            self.rot)  # set the first offset for shooting
        self.offset_2 = pygame.Vector2(25, 40).rotate(
            self.rot)  # set the second offset for shooting
        self.firePoint_1 = pygame.Vector2(self.rect.center) + pygame.Vector2(
            self.offset_1)  # first firepoint is the center + first offset
        self.firePoint_2 = pygame.Vector2(self.rect.center) + pygame.Vector2(
            self.offset_2)  # second firepoint is the center + second offset
        super().__init__(pos, group, self.image, self.speed,
                         self.hp)  # initialize the enemy with the shooter data
        self.shootTime = 500  # set shooter enemies fire rate.
        self.lastShotTime = 0  # initialize lastShotTime to 0, to make the enemy fire in intervals
        self.fire_point_toggle = True  # toggle to swtich firepoints

    def shoot(self):  # shooting function
        self.firePointLocation()  # set the firepoint locations
        if ((pygame.time.get_ticks() - self.lastShotTime) > self.shootTime
        ):  # check if the enemy has fired within the last shootTime ms
            point = self.firePoint_2 if self.fire_point_toggle else self.firePoint_1  # set the point to whichever firepoint the toggle says to
            self.fire_point_toggle = not self.fire_point_toggle  # invert the toggle
            rocket = Rocket(point, self.group,
                            -self.rot)  # create a new rocket object
            rocket.orientation()  # orient the rocket
            rocketGroup.add(rocket)  # add it to the rocket group
            self.lastShotTime = pygame.time.get_ticks() + random.randint(
                -100, 100)  # set lastShotTime to current time with some randomness

    def firePointLocation(self):  # function to offset the firepoints
        self.offset_1 = pygame.Vector2(-25, 40).rotate(
            self.rot)  # set firepoint 1 offset and rotate it
        self.offset_2 = pygame.Vector2(25, 40).rotate(
            self.rot)  # set firepoint 2 offset and rotate it
        self.firePoint_1 = pygame.Vector2(self.rect.center) + pygame.Vector2(
            self.offset_1)  # move the firepoint to the new offset and rotation
        self.firePoint_2 = pygame.Vector2(self.rect.center) + pygame.Vector2(
            self.offset_2)  # move the firepoints to the new offset and rotation

    def update(self, *args, **kwargs):  # update the shooter
        if (self.explodeTime == -1):  # check if the shooter has exploded (died)
            self.findPlayer(kwargs.get('player'))  # rotate toward the player
            self.rot = self.findPlayer(kwargs.get(
                'player'))  # set self.rot to the angle of rotation to the player
            self.move()  # move toward the player
            if (self.rangeRect.colliderect(
                    kwargs.get('player'))):  # if the player is in the range rect
                self.shoot()  # shoot toward the player
            self.rangeRect = pygame.Rect(self.pos[0] - 300, self.pos[1] - 300, 600,
                                         600)  # update the range rect
        else:  # if the enemy has exploded (died)
            if (pygame.time.get_ticks() - self.explodeTime
                    > 300):  # if the enemy has exploded for more than 300 ms
                self.kill(
                )  # remove enemy from all groups (python will automatically delete it)
                r = random.randint(
                    1, 25)  # random int to see if a powerup will be dropped
                if (r == 1 or r == 2):  # if the random number is 1 or 2
                    p = HealthPowerUp(self.pos, self.group)  # make a new health powerup
                    powerUpGroup.add(p)  # add the powerup to the group
                elif (r == 3):  # if r is 3
                    p = FireRatePowerUp(self.pos, self.group)  # make a fire rate powerup
                    powerUpGroup.add(p)  # add it to the group


class Rocket(pygame.sprite.Sprite):  # Rocket class for shooter enemy

    def __init__(self, pos, group, rot):  # constructor for rocket class
        super().__init__(
            group
        )  # init the pygame.sprite.Sprite and pass group to put it inside the group
        self.image = pygame.transform.scale(
            pygame.image.load('rocket.png').convert_alpha(),
            (11 * 1.5, 36 * 1.5))  # load and scale the rocket image
        self.image = pygame.transform.rotate(
            self.image.convert_alpha(),
            180)  # rotate image 180 degrees to align it with the visuals

        self.rect = self.image.get_rect(center=pos)  # make rect from the image
        self.speed = 5  # set rocket speed
        self.pos = pos  # set position
        self.movement = pygame.Vector2(0, 1)  # initialize movement vector
        self.clean_image = self.image  # make copy of image to transform
        self.targetRot = rot  # target rotation to rotate to
        self.explodeTime = -1  # initialize explode time

    def orientation(self):  # function to orient the rocket with the enemy
        self.image = pygame.transform.rotate(
            self.clean_image,
            self.targetRot)  # rotate the image to the target rotation
        self.movement = self.movement.rotate(
            self.targetRot)  # rotate the movement vector to the target rotation
        self.movement.x = -self.movement.x  # invert x value to correct movement

    def forward(self):  # move forward
        self.pos += self.movement * self.speed  # update pos by unit movement * speed vector
        self.rect = self.image.get_rect(center=self.pos)  # update the rect

    def explode(self):  # function to explode the rocket
        if (self.explodeTime == -1):  # check if rocket has exploded
            self.explodeTime = pygame.time.get_ticks(
            )  # set explode time to current time
            self.image = pygame.image.load(
                'explosion.png').convert_alpha()  # change image to explosion
            self.image = pygame.transform.scale(self.image,
                                                (50, 50))  # scale explosion iamge
            self.rect = self.image.get_rect(
                center=self.pos)  # new rect for new image

    def update(self, *args, **kwargs):  # update the rocket
        if (self.explodeTime == -1):  # if not exploded
            self.forward()  # move forward
        else:  # if exploded
            if (pygame.time.get_ticks() - self.explodeTime
                    > 300):  # wait until 300 ms have passed since explosion
                self.kill()  # remove rocket from all groups


class Laser(pygame.sprite.Sprite):  # laser class for player

    def __init__(self, pos, group, rot):  # constructor for laser
        super().__init__(group)  # initialize pygame.sprite.sprite
        self.image = pygame.image.load(
            'laser.png').convert_alpha()  # load and convert laser image
        self.rect = self.image.get_rect(center=pos)  # make rect from image
        self.speed = 30  # set laser speed
        self.pos = pos  # set laser pos
        self.movement = pygame.Vector2(0, 1)  # initialize movement vector
        self.clean_image = self.image  # clean image for transformations
        self.targetRot = rot  # set target rotation

    def orientation(self):  # orient the laser
        self.image = pygame.transform.rotate(
            self.clean_image,
            self.targetRot)  # rotate the target image to the target rotation
        self.movement = self.movement.rotate(
            self.targetRot)  # rotation of the movement vector
        self.movement.x = -self.movement.x  # invert movement x

    def forward(self):  # move forward function
        self.pos += self.movement * self.speed  # update pos wiht movement and speed
        self.rect = self.image.get_rect(center=self.pos)  # update the rect

    def update(self, *args, **kwargs):  # update the sprite
        self.forward()  # move forward


class HealthPowerUp(pygame.sprite.Sprite):  # health powerup class

    def __init__(self, pos, group):  # constructor for the health power up
        super().__init__(group)  # init parent class with group
        self.pos = pos  # set pos
        self.group = group  # set group
        self.image = pygame.transform.scale(
            pygame.image.load('hpPowerUp.png').convert_alpha(),
            (32, 32))  # transform and load the image
        self.rect = self.image.get_rect(center=pos)  # set the rect


class FireRatePowerUp(pygame.sprite.Sprite):  # fire rate  powerup class

    def __init__(self, pos, group):  # constructor for the fire rate  power up
        super().__init__(group)  # init parent class with group
        self.pos = pos  # set pos
        self.group = group  # set group
        self.image = pygame.transform.scale(
            pygame.image.load('fireRatePowerUP.png').convert_alpha(),
            (32, 32))  # transform and load the image
        self.rect = self.image.get_rect(center=pos)  # set the rect


class Player(pygame.sprite.Sprite):  # The Player Class

    def __init__(self, pos, group):  # constructor for the player class
        super().__init__(group)  # init the pygame.sprite.Sprite class with group
        self.border = {
            'left': 0,
            'right': WIDTH,
            'top': 80,
            'bottom': HEIGHT
        }  # set the borders of the screen
        self.image = pygame.transform.scale(
            pygame.image.load('player.png').convert_alpha(),
            (113 * 0.75, 89 * 0.75))  # scale and load the image
        self.rect = self.image.get_rect(center=pos)  # set the rect of the player
        self.speed = 3.5  # set player speed
        self.hp = 10  # set the player health
        self.pos = pos  # set player pos
        self.group = group  # set player group
        self.firePoint_1 = pygame.Vector2(
            self.rect.centerx - 22.5, self.rect.centery + 25)  # first firepoint
        self.firePoint_2 = pygame.Vector2(
            self.rect.centerx + 22.5, self.rect.centery + 25)  # second firepoint
        self.movement = pygame.Vector2(0, 0)  # initialize movement for player
        self.clean_image = self.image  # clean image to transform
        self.rot = 0  # initialize rotation for player
        self.shootTime = 133  # shooting cooldown for player
        self.lastShotTime = 0  # shooting time tracker for player
        self.fire_point_toggle = True  # toggle which firepoint to shoot from
        self.lastDamage = 0  # variable to check when the player was last hit
        self.iFrame = 200  # variable to give player invincibility after hit
        self.mask = pygame.mask.from_surface(
            self.image)  # mask for exact collisions
        self.shooting = False  # variable to shoot

    def rotation(self):  # function to rotate the player
        mouseX, mouseY = pygame.mouse.get_pos(
        )  # put mouse x and y in mouseX and mouseY
        angle = (180 / math.pi) * math.atan2(
            mouseY - self.rect.centery, mouseX -
            self.rect.centerx)  # calculate the angle to the mouse from the player
        self.rot = -angle + 90  # align the angle with the image
        self.image = pygame.transform.rotate(
            self.clean_image, self.rot)  # rotate the clean image to the angle
        self.rect = self.image.get_rect(center=self.pos)  # update the rect

    def firePointLocation(self):  # function to find the firepoint location
        self.offset_1 = pygame.Vector2(-22.5, 50).rotate(
            -self.rot)  # calculating the offset for the first firepoint
        self.offset_2 = pygame.Vector2(22.5, 50).rotate(
            -self.rot)  # calculating the offset for the second firepoint
        self.firePoint_1 = pygame.Vector2(self.rect.center) + pygame.Vector2(
            self.offset_1)  # set the first firepoint location with offset
        self.firePoint_2 = pygame.Vector2(self.rect.center) + pygame.Vector2(
            self.offset_2)  # set the second firepoint location with offset

    def move(self):  # function to move the player
        if (self.rect.right > self.border.get('right')
                and self.movement.x > 0):  # check if the player is in bounds
            self.movement.x = 0  # set movement x to 0
        if (self.rect.left < self.border.get('left')
                and self.movement.x < 0):  # check if the player is in bounds
            self.movement.x = 0  # set movement x to 0
        if (self.rect.top < self.border.get('top')
                and self.movement.y < 0):  # check if the player is in bounds
            self.movement.y = 0  # set movement y to 0
        if (self.rect.bottom > self.border.get('bottom')
                and self.movement.y > 0):  # check if the player is in bounds
            self.movement.y = 0  # set movement y to 0
        self.pos += self.movement * self.speed  # update pos by movement and speed
        self.rect = self.image.get_rect(center=self.pos)  # update rect

    def takeDamage(self):  # function to take damage
        if (
                (pygame.time.get_ticks() - self.lastDamage) > self.iFrame
        ):  # check if the player has taken damage in the duration of the i frames
            self.hp -= 1  # subtract 1 from hp
            self.lastDamage = pygame.time.get_ticks(
            )  # set last damage taken to current time

    def shoot(self):  # function to shoot lasers
        self.firePointLocation()  # set the fire point locations
        if ((pygame.time.get_ticks() - self.lastShotTime) > self.shootTime
        ):  # check if the player has last shoot within the shoot time
            point = self.firePoint_2 if self.fire_point_toggle else self.firePoint_1  # set the point to the firepoint that the toggle decided
            self.fire_point_toggle = not self.fire_point_toggle  # invert the toggle
            laser = Laser(point, self.group, self.rot)  # make a new laser object
            laser.orientation()  # orient the laser
            laserGroup.add(laser)  # add laser to the laser group
            self.lastShotTime = pygame.time.get_ticks(
            )  # set last shot time to current time

    def input(self, event):  # function to get input
        if event.type == pygame.KEYDOWN:  # check if a key is down
            if event.key == pygame.K_d:  # if the key is the D key
                self.movement.x = 1  # set movement x to 1
            if event.key == pygame.K_a:  # if the key is the A key
                self.movement.x = -1  # set movement x to -1
            if event.key == pygame.K_w:  # if the key is the W key
                self.movement.y = -1  # set movement y to -1
            if event.key == pygame.K_s:  # if the key is the S key
                self.movement.y = 1  # set movement y to 1
        if event.type == pygame.KEYUP:  # if keys are up
            if event.key == pygame.K_d or event.key == pygame.K_a:  # if the key is d or a
                self.movement.x = 0  # set movement x to 0
            if event.key == pygame.K_w or event.key == pygame.K_s:  # if the key is w or s
                self.movement.y = 0  # set movement y = 0
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # if the left mouse button is clicked
            self.shooting = True  # start shooting
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:  # if the left mouse button is not clicked
            self.shooting = False  # stop shooting

        if (self.shooting):  # check if shooting is true
            self.shoot()  # shoot lasers

    def update(self, *args, **kwargs):  # update the player
        self.move()  # move player
        self.rotation()  # rotate that player
        self.firePointLocation()  # set the fire point location


class CameraGroup(pygame.sprite.Group):  # the camera class

    def __init__(self):  # init the camera
        super().__init__()  # init the super class but no group is needed
        self.display_surface = pygame.display.get_surface(
        )  # get the screen from pygame

        # this class has lots of built in functions to make rendering easier.


class Ground(pygame.sprite.Sprite):  # ground class
    def __init__(self, pos, group):  # init ground
        super().__init__(group)  # init parent class
        self.image = pygame.transform.scale(
            pygame.image.load('map.png').convert_alpha(),
            (834 * 4.1, 353 * 4.1))  # load and scale ground image
        self.rect = self.image.get_rect(center=pos)  # set ground rect


camera = CameraGroup()  # making a camera object
ground = Ground([80, 80], camera)  # making a ground object

player = Player([WIDTH / 2, HEIGHT / 2], camera)  # making a player object

fpsClock = pygame.time.Clock()  # a clock object to tick fps
enemyGroup = pygame.sprite.Group()  # an enemy group to store enemies
rocketGroup = pygame.sprite.Group()  # a rocket group to store rockets
laserGroup = pygame.sprite.Group()  # laser group to store lasers
powerUpGroup = pygame.sprite.Group()  # a powerup group to store powerups
fireRateTimer = 0  # variable to adjust how long the fire rate powerup lasts

healthBar = pygame.transform.scale(
    pygame.image.load('healthBar.png').convert_alpha(),
    (500 * 0.5, 60 * 0.5))  # image for the health bar
health_rect = healthBar.get_rect(topleft=(50, 25))  # rect for the health bar

wave = 0  # wave counter
enemySpawnCounter = 0  # counting enemies in each wave
enemySpawnGap = pygame.time.get_ticks()  # a gap for each spawning enemy

bombEnemySpawnPoints = [(-600, 800), (2000, 600), (-600, -600), (2000, -900),
                        (400, 2000),
                        (1000, 2000)]  # spawn points for bomber enemies
shooterEnemySpawnPoints = [(-300, 400), (1600, 300), (-300, -100),
                           (1700, -300), (400, 1000),
                           (1000, 1000)]  # spawn points for shooter enemies

waveTextTimer = 0  # timer to show wave text on screen

font = pygame.font.Font("font.ttf", 30)  # loading a font
waveText = font.render(f"Wave: {wave}", True,
                       (255, 255, 25))  # initializing the wave text
waveTextRect = waveText.get_rect(center=(1200, 40))  # getting the wave rect

gameState = "MainMenu"  # setting the game state
highscoreFile = open('highscore.txt', 'r')  # open highscore file
highscore = int(highscoreFile.read())  # get highscore

while True:  # game loop
    if (gameState == "MainMenu"):  # check if game state is main menu
        highscore = int(open('highscore.txt', 'r').read())  # update the highscore

    screen.fill((0, 0, 0))  # fill background to black
    for event in pygame.event.get():  # loop through pygame eevnts
        if event.type == pygame.QUIT:  # if quitting
            pygame.quit()  # quit
            exit()  # exit the code
        if event.type == pygame.KEYDOWN:  # if keys are down
            if event.key == pygame.K_ESCAPE:  # if its the escape key
                if gameState == "Play":  # if Play state
                    gameState = "Pause"  # pause the game
                elif gameState == "Pause":  # if pause state
                    gameState = "Play"  # start playing
        if (gameState == "Play"):  # if play state
            player.input(event=event)  # pass input to player
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and gameState
                == "Tutorial1"):  # if on the first tutorial page and mouse is down
            if (backRect.collidepoint(
                    pygame.mouse.get_pos())):  # if clicking the back button
                gameState = "MainMenu"  # go back to main menu
            if (nextRect.collidepoint(
                    pygame.mouse.get_pos())):  # if clickng the next button
                gameState = "Tutorial2"  # go to the nex tutorial page
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and gameState
                == "Tutorial2"):  # if on the second tutorial page and mouse is down
            if (backRect.collidepoint(
                    pygame.mouse.get_pos())):  # if clicking the back button
                gameState = "Tutorial1"  # go to first tutorial page
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and gameState == "MainMenu"):  # if on main menu and mouse is down
            if (tutorialRect.collidepoint(
                    pygame.mouse.get_pos())):  # if clicking how to play button
                gameState = "Tutorial1"  # go to first tutorial page
        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and gameState == "MainMenu"):  # if on main menu and mouse is down
            if (startRect.collidepoint(
                    pygame.mouse.get_pos())):  # if clicking the start button
                gameState = "Play"  # go to game screen

        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and gameState == "Gameover"):  # if on game over and mouse is down
            if (mainMenuRect.collidepoint(
                    pygame.mouse.get_pos())):  # if clicking main menu button
                gameState = "MainMenu"  # go to main menu

    if (gameState == "MainMenu"):  # if on main menu
        font = pygame.font.Font("font.ttf", 70)  # update font to be bigger

        startText = font.render("Start", True,
                                (255, 255, 25))  # write start button text
        startRect = startText.get_rect(center=(WIDTH / 2, HEIGHT / 2 -
                                               100))  # make start button rect
        tutorialText = font.render("How To Play", True,
                                   (255, 255, 25))  # write how to play text
        tutorialRect = tutorialText.get_rect(center=(WIDTH / 2, HEIGHT / 2 +
                                                     100))  # make how to play rect

        screen.blit(startText, startRect)  # blit start to screen
        screen.blit(tutorialText, tutorialRect)  # blit how to play to screen

    if (gameState == "Play"):  # if on play state

        camera.update(player=player)  # update the camera with player passed in it
        camera.draw(screen)  # draw using the camera draw function
        for l in laserGroup.sprites():  # loop through the laser group
            if (l.rect.left <= player.border.get('left')
                    or l.rect.right >= player.border.get('right')
                    or l.rect.top <= player.border.get('top')
                    or l.rect.bottom >= player.border.get('bottom')
            ):  # check if the laser is inside the bounds
                l.kill()  # delete the laser object
            for e in enemyGroup.sprites():  # loop through enemy sprites
                if (e.explodeTime == -1):  # if enemy has not exploded yet
                    if l.rect.colliderect(e):  # if the enemy collided with a laser
                        e.hp -= 1  # lower enemy hp by 1
                        if l in laserGroup.sprites(
                        ):  # check if the laser is inside the lasergroup  (make sure we dont delete the same laser twice)
                            l.kill()  # delete laser

        for e in enemyGroup.sprites():  # loop through enemy group
            if (e.hp <= 0):  # if enemy has less than or equal to 0 hp
                e.explode()  # explode the enemy

        for p in powerUpGroup.sprites():  # loop through powerups
            if (player.rect.colliderect(p.rect)):  # check collision with player
                if (
                        type(p) == HealthPowerUp and player.hp < 10
                ):  # if the powerup is a health powerup and the player has less than 10 hp
                    player.hp += 1  # heal the player
                    p.kill()  # kill the powerup
                elif (type(p) == FireRatePowerUp
                ):  # if the powerup is a fire rate powerup
                    p.kill()  # kill the powerup
                    player.shootTime = 0  # set platyer shoot time to 0 so the player can instantly shoot
                    fireRateTimer = pygame.time.get_ticks(
                    )  # set the timer to current time

        if (pygame.time.get_ticks() - fireRateTimer
                >= 2000):  # check if the powerup has been active for 2 seconds
            player.shootTime = 133  # revert shoot time of player

        for rocket in rocketGroup.sprites(
        ):  # loop through rockets in rokcet group
            # check if rockets are in bounds
            if (rocket.rect.left <= player.border.get('left')
                    or rocket.rect.right >= player.border.get('right')
                    or rocket.rect.top <= player.border.get('top')
                    or rocket.rect.bottom >= player.border.get('bottom')):
                rocket.kill()  # kill the rocket is not in bounds

        collidedRockets = pygame.sprite.spritecollide(
            player, rocketGroup.sprites(), False, pygame.sprite.collide_mask
        )  # built in function that returns a list of  objects colliding with a mask
        if (collidedRockets):  # if the list is not empty
            for rocket in collidedRockets:  # loop through the list
                if (rocket.explodeTime == -1):  # if the rocket has not exploded
                    player.takeDamage()  # player takes damage
                    rocket.explode()  # explode the rocket

        collidedEnemies = pygame.sprite.spritecollide(
            player, enemyGroup.sprites(), False, pygame.sprite.collide_mask
        )  # built in function that returns a list of  objects colliding with a mask
        if (collidedEnemies):  # if the list is not empty
            for enemy in collidedEnemies:  # loop through enemy collisions
                if (enemy.explodeTime == -1 and type(enemy)
                        == bombEnemy):  # if the enemy has not exploded and is a bomber
                    enemy.explode()  # explode the enemy
                    player.takeDamage()  # damage the player

        if (enemySpawnCounter == 0):  # if there are no enemies in the current wave
            wave += 1  # start a new wave
            waveTextTimer = pygame.time.get_ticks(
            )  # set the wave timer to current time
            enemySpawnGap = pygame.time.get_ticks()  # set spawn gap to current time
            enemySpawnCounter += 1  # up the spawn coutner
            # make 1 new enemy
            enemy = bombEnemy(
                bombEnemySpawnPoints[random.randint(0,
                                                    len(bombEnemySpawnPoints) - 1)],
                camera) if random.randint(0, 1) == 1 else shooterEnemy(
                shooterEnemySpawnPoints[random.randint(
                    0,
                    len(shooterEnemySpawnPoints) - 1)], camera)
            enemyGroup.add(enemy)  # add new enemy to enemy group

        if (pygame.time.get_ticks() - waveTextTimer
                < 2000):  # check if the wave text timer is up
            font = pygame.font.Font("font.ttf", 70)  # set font to 70 pixels
            waveText = font.render(f"Wave: {wave}", True,
                                   (255, 255, 25))  # write wave text
            waveTextRect = waveText.get_rect(center=(WIDTH / 2,
                                                     HEIGHT / 2))  # get wave rect
        else:  # if the timer is up
            font = pygame.font.Font("font.ttf", 30)  # set font to 30 pixels
            waveText = font.render(f"Wave: {wave}", True,
                                   (255, 255, 25))  # write awave text
            waveTextRect = waveText.get_rect(center=(1200, 40))  # get wave rect

        # the wave text changed position and size depending on the timer

        if (pygame.time.get_ticks() - enemySpawnGap
                > wave * 50):  # check if aan enemy spawned within the spawntime that depends on the wave
            if (enemySpawnCounter
                    < wave * 3):  # if there are less than wave*3 enemies
                # spawn a new enemy
                enemy = bombEnemy(
                    bombEnemySpawnPoints[random.randint(0,
                                                        len(bombEnemySpawnPoints) -
                                                        1)],
                    camera) if random.randint(0, 1) == 1 else shooterEnemy(
                    shooterEnemySpawnPoints[random.randint(
                        0,
                        len(shooterEnemySpawnPoints) - 1)], camera)
                enemyGroup.add(enemy)  # put the enemy in the enemy group
                enemySpawnGap = pygame.time.get_ticks(
                )  # set the enemy spawn gap to current time
                enemySpawnCounter += 1  # up the counter of enemies

        if (enemySpawnCounter >= wave * 3 and len(enemyGroup.sprites())
                == 0):  # if the wave is done spawning enemies and all enemies are dead
            enemySpawnCounter = 0  # set enemy spawn counter to 0 and a new wave will start

        pygame.draw.rect(
            screen, (0, 0, 0),
            (0, 0, WIDTH,
             80))  # Rect on top to show the health bar and wave number
        if (player.hp > 0):  # check if player has more than 0 hp
            pygame.draw.rect(screen, (255 / player.hp, 25 * player.hp, 0),
                             (health_rect.left + 22, health_rect.top + 5,
                              player.hp * 22, 20))  # display the health bar

        screen.blit(healthBar, health_rect)  # blit the health bar
        screen.blit(waveText, waveTextRect)  # blit the wave text

        if (player.hp <= 0):  # if the player has died
            for sprite in camera.sprites():  # loop through sprites
                sprite.kill()  # kill every sprite
            ground = Ground([80, 80], camera)  # reseting
            player = Player([WIDTH / 2, HEIGHT / 2], camera)  # resetting
            fpsClock = pygame.time.Clock()  # restting
            enemyGroup = pygame.sprite.Group()  # resetting
            rocketGroup = pygame.sprite.Group()  # resseting
            laserGroup = pygame.sprite.Group()  # restting
            powerUpGroup = pygame.sprite.Group()  # restting
            fireRateTimer = 0  # restting
            survivedWaves = wave - 1  # setting survived waves to one less than the wave you died on
            wave = 0  # restting
            enemySpawnCounter = 0  # restting
            enemySpawnGap = pygame.time.get_ticks()  # restting
            waveTextTimer = 0  # restting
            gameState = "Gameover"  # setting game state to game over
    if (gameState == 'Pause'):  # if game state is paused

        font = pygame.font.Font("font.ttf", 70)  # set font size to 70
        pauseText = font.render("Game Paused", True,
                                (255, 255, 255))  # render game paused
        pauseRect = pauseText.get_rect(center=(WIDTH / 2,
                                               HEIGHT / 2 - 200))  # get rect
        unpauseText = font.render("Press Escape to unpause", True,
                                  (255, 255, 255))  # render escape to unpause
        unpauseRect = unpauseText.get_rect(center=(WIDTH / 2,
                                                   HEIGHT / 2 + 200))  # get rect

        screen.blit(pauseText, pauseRect)  # blit pause text
        screen.blit(unpauseText, unpauseRect)  # blit unpause text
    if (gameState == 'Gameover'):  # if game over
        font = pygame.font.Font("font.ttf", 70)  # set font to 70
        if (survivedWaves > highscore):  # if there is a new highscore
            highscoreText = font.render("NEW HIGHSCORE!", True,
                                        (255, 255, 25))  # set highscore text
            highscoreRect = highscoreText.get_rect(
                center=(WIDTH / 2, HEIGHT / 2 - 200))  # get highscore rect
            screen.blit(highscoreText, highscoreRect)  # blit the highscore text
            highscoreFile = open('highscore.txt',
                                 'w')  # open highscore file in write mode
            highscoreFile.write(str(survivedWaves))  # write the new highscore
        else:  # if there is not a new highscore
            gameOverText = font.render("DEFEAT", True,
                                       (255, 125, 125))  # set game over text
            gameOverRect = gameOverText.get_rect(center=(WIDTH / 2, HEIGHT / 2 -
                                                         200))  # get game over rect
            screen.blit(gameOverText, gameOverRect)  # blit gameover text

        survivedText = font.render(f"You Survived {survivedWaves} waves", True,
                                   (255, 125, 125))  # set survived text
        survivedRect = survivedText.get_rect(center=(WIDTH / 2, HEIGHT /
                                                     2))  # get survived rect
        mainMenuText = font.render("MAIN MENU", True,
                                   (255, 255, 25))  # set main menu button text
        mainMenuRect = mainMenuText.get_rect(
            center=(WIDTH / 2, HEIGHT / 2 + 200))  # get main menu button rect

        screen.blit(survivedText, survivedRect)  # blit survive text

        screen.blit(mainMenuText, mainMenuRect)  # blit main menu button

    if (gameState == "Tutorial1"):  # if gamestate is first tutorial
        screen.fill((0, 0, 0))  # fill screen with black background
        font = pygame.font.Font("font.ttf", 30)  # set font size to 30

        backButton = font.render("Back", False,
                                 (255, 255, 25))  # render back button text
        backRect = backButton.get_rect(center=(100, 100))  # get back button rect

        tutorial = font.render("How to play", True,
                               (255, 255, 25))  # render tutorial text
        tutorialRect = tutorial.get_rect(center=(WIDTH / 2,
                                                 90))  # get tutorial rect

        nextButton = font.render("Next", False,
                                 (255, 255, 25))  # render next button text
        nextRect = nextButton.get_rect(center=(1400, 100))  # get the next rect

        text1 = font.render(
            "Use WASD to move around, and use the mouse to aim and shoot.", True,
            (255, 255, 25))  # render text1
        text2 = font.render(
            "Enemies will spawn each wave and try to kill you. Shoot them to kill them.",
            True, (255, 255, 25))  # render text2
        text3 = font.render(
            "- These are bombers. They are quick and will explode near you.", True,
            (255, 255, 25))  # render text3
        text4 = font.render(
            "- These are shooters. They are slow, but they will shoot you.", True,
            (255, 255, 25))  # render text4

        bomb = pygame.transform.scale(
            pygame.image.load("bombEnemy.png").convert_alpha(),
            (107 * 0.6, 83 * 0.6))  # get bomb image and scale it
        bombRect = bomb.get_rect(center=(300, 350))  # get bomb rect

        shooter = pygame.transform.scale(
            pygame.image.load("shooterEnemy.png").convert_alpha(),
            (107 * 0.6, 83 * 0.6))  # get shooter iamge and scale it
        shooterRect = shooter.get_rect(center=(300, 450))  # get shooter rect

        text1rect = text1.get_rect(center=(WIDTH / 2, 200))  # get rect of text1
        text2rect = text2.get_rect(center=(WIDTH / 2, 250))  # get rect of text2
        text3rect = text3.get_rect(center=(820, 350))  # get rect of text3
        text4rect = text4.get_rect(center=(820, 450))  # get rect of text4

        screen.blit(bomb, bombRect)  # blit  to screen
        screen.blit(shooter, shooterRect)  # blit  to screen
        screen.blit(text1, text1rect)  # blit  to screen
        screen.blit(text2, text2rect)  # blit  to screen
        screen.blit(text3, text3rect)  # blit  to screen
        screen.blit(text4, text4rect)  # blit  to screen

        screen.blit(backButton, backRect)  # blit  to screen
        screen.blit(nextButton, nextRect)  # blit  to screen
        screen.blit(tutorial, tutorialRect)  # blit  to screen

    if (gameState == "Tutorial2"):  # if on second tutorial page
        screen.fill((0, 0, 0))
        font = pygame.font.Font("font.ttf", 30)

        tutorial = font.render("How to play", True,
                               (255, 255, 25))  # render tutorial text
        tutorialRect = tutorial.get_rect(center=(WIDTH / 2,
                                                 90))  # get tutorial rect
        backButton = font.render("Back", False, (255, 255, 25))  # render back text

        text1 = font.render(
            "Your goal is to survive  the waves of enemies that come to kill you. ",
            True, (255, 255, 25))  # render text1
        text2 = font.render(
            "Defeated Enemies will drop Power-Ups to help you on your journey.",
            True, (255, 255, 25))  # render text2
        text3 = font.render(
            "- These are health boosters. Picking one up will heal you by 1 hp.",
            True, (255, 255, 25))  # render text3
        text4 = font.render(
            "- These are laser boosters. Picking this up will make you shoot  ",
            True, (255, 255, 25))  # render text4
        text5 = font.render("faster for a few seconds.", True,
                            (255, 255, 25))  # render text5

        health = pygame.transform.scale(
            pygame.image.load('hpPowerUp.png').convert_alpha(),
            (32, 32))  # get health image
        healthRect = health.get_rect(center=(300, 350))  # get health rect
        laser = pygame.transform.scale(
            pygame.image.load('fireRatePowerUP.png').convert_alpha(),
            (32, 32))  # get fire rate powerup image
        laserRect = laser.get_rect(center=(300, 450))  # get fire rate rect

        text1rect = text1.get_rect(center=(WIDTH / 2, 200))  # get rect for text 1
        text2rect = text2.get_rect(center=(WIDTH / 2, 250))  # get rect for text 2
        text3rect = text3.get_rect(center=(820, 350))  # get rect for text 3
        text4rect = text4.get_rect(center=(820, 450))  # get rect for text 4
        text5rect = text5.get_rect(center=(550, 500))  # get rect for text 5

        backRect = backButton.get_rect(center=(100,
                                               100))  # get rect for back buton

        screen.blit(health, healthRect)  # blit  to screen
        screen.blit(laser, laserRect)  # blit  to screen
        screen.blit(tutorial, tutorialRect)  # blit  to screen
        screen.blit(text1, text1rect)  # blit  to screen
        screen.blit(text2, text2rect)  # blit  to screen
        screen.blit(text3, text3rect)  # blit  to screen
        screen.blit(text4, text4rect)  # blit  to screen
        screen.blit(text5, text5rect)  # blit  to screen

        screen.blit(backButton, backRect)  # blit  to screen

    pygame.display.update()  # update display

    fpsClock.tick(60)  # tick fps clock
